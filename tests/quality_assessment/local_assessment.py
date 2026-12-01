import json
import os
import re
import subprocess
import sys
import time
from contextlib import ExitStack
from pathlib import Path
from urllib.parse import urlparse

import httpx
from pymongo import MongoClient


ROOT = Path(__file__).resolve().parent
SOURCE = Path(os.environ.get('NIDIKO_SOURCE', ROOT.parents[1])).resolve()
API = 'http://localhost:8008/api'
FRONTEND = 'http://localhost:5173'
MONGO_URI = 'mongodb://127.0.0.1:27143'
RUN_ID = time.time_ns()
DATABASE = f'nidiko_functional_quality_{RUN_ID}'
CHROME = Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
EVIDENCE = ROOT.parents[1] / 'test-results' / 'quality-assessment' / str(RUN_ID)
TARGET_TITLE = 'Iskanje informacij z umetno inteligenco'
CASES = [
    {'id': 'F01', 'path': 'quality_seq', 'answers': {'a': True, 'b': True}, 'expected': [None, None]},
    {'id': 'F02', 'path': 'quality_seq', 'answers': {'a': False}, 'expected': ['quality_module_a', 'quality_unit_a']},
    {'id': 'F03', 'path': 'quality_seq', 'answers': {'a': True, 'b': False}, 'expected': ['quality_module_b', 'quality_unit_b']},
    {'id': 'F04', 'path': 'quality_parallel', 'answers': {'a': False, 'b': True}, 'expected': ['quality_module_a', 'quality_unit_a']},
    {'id': 'F05', 'path': 'quality_parallel', 'answers': {'a': True, 'b': False}, 'expected': ['quality_module_b', 'quality_unit_b']},
]


def save(name, value):
    (EVIDENCE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def setup_database():
    sys.path.insert(0, str(SOURCE / 'backend/tests/functional'))
    from local_environment import seed_database
    seed_database(MONGO_URI, DATABASE)
    with MongoClient(MONGO_URI) as mongo:
        db = mongo[DATABASE]
        module_template = db.modules.find_one({'_id': 'mod_001'})
        unit_template = db.learning_units.find_one({'_id': 'ue_001'})
        path_template = db.learning_paths.find_one({'_id': 'up_001'})
        for unit in ('a', 'b', 'c'):
            topic = {**unit_template['content_topics'][0], 'id': f'quality_topic_{unit}', 'title': f'Testna kompetenca {unit.upper()}'}
            question = {**unit_template['self_assessment_questions'][0], 'id': f'quality_question_{unit}',
                        'question': f'Ali prepoznam testno kompetenco {unit.upper()}?', 'related_topic': topic['title'],
                        'related_topic_id': topic['id']}
            db.learning_units.insert_one({**unit_template, '_id': f'quality_unit_{unit}', 'title': f'Testna enota {unit.upper()}',
                                          'content_topics': [topic], 'self_assessment_questions': [question]})
            db.modules.insert_one({**module_template, '_id': f'quality_module_{unit}', 'title': f'Testni modul {unit.upper()}',
                                    'learning_units': [{'learning_unit_id': f'quality_unit_{unit}', 'order': 1,
                                                        'parallel_group': None, 'is_required': True, 'prerequisites': []}]})
        for suffix, specs in {'seq': [('a', 1, None, []), ('b', 2, None, ['a'])],
                              'parallel': [('a', 1, 'quality_pair', []), ('b', 1, 'quality_pair', []),
                                           ('c', 2, None, ['a', 'b'])]}.items():
            steps = [{'type': 'module', 'ref_id': f'quality_module_{module}', 'order': order, 'parallel_group': group,
                      'is_required': True, 'prerequisites': [f'quality_module_{item}' for item in prerequisites]}
                     for module, order, group, prerequisites in specs]
            db.learning_paths.insert_one({**path_template, '_id': f'quality_{suffix}', 'title': f'Testni primer {suffix}', 'steps': steps})


def assess_recommendations():
    rows = []
    with httpx.Client(timeout=10, trust_env=False) as client:
        for case in CASES:
            target = {'target_type': 'learning_path', 'target_id': case['path']}
            questionnaire = client.get(API + '/questionnaires', params=target)
            questionnaire.raise_for_status()
            questions = {q['learning_unit_id'].rsplit('_', 1)[-1]: q for q in questionnaire.json()['questions']}
            answer_fields = ('question', 'type', 'learning_path_id', 'module_id', 'learning_unit_id')
            answers = [{**{field: questions[label][field] for field in answer_fields},
                        'question_id': questions[label]['id'], 'answer': value} for label, value in case['answers'].items()]
            response = client.post(API + '/assessments/evaluate', json={**target, 'user_id': f'guest_{case["id"]}', 'answers': answers})
            payload = response.json()
            actual = [payload.get('start_module_id'), payload.get('start_learning_unit_id')]
            passed = (response.status_code == 200 and payload.get('target_id') == case['path']
                      and {'start_module_id', 'start_learning_unit_id'} <= payload.keys() and actual == case['expected'])
            rows.append({**case, 'submitted': answers, 'http_status': response.status_code, 'actual': actual,
                         'recommendation_lists': {key: payload.get(key) for key in ('recommended_next_modules', 'recommended_next_learning_units')},
                         'passed': passed})
    result = {'passed': sum(row['passed'] for row in rows), 'total': len(rows), 'rows': rows}
    save('funkcionalna-pravilnost.json', result)
    print('Funkcionalna pravilnost: ' + json.dumps([{k: row[k] for k in ('id', 'expected', 'actual', 'passed')} for row in rows]), flush=True)


def keyboard_test():
    from playwright.sync_api import sync_playwright

    steps = []
    trace = []
    with sync_playwright() as browser_driver:
        browser = browser_driver.chromium.launch(executable_path=str(CHROME), headless=True)
        context = browser.new_context(viewport={'width': 1280, 'height': 850}, locale='sl-SI')
        page = context.new_page()
        page.set_default_timeout(5000)
        browser_info = browser.version

        def press(key):
            page.keyboard.press(key)
            trace.append({'key': key, 'page': urlparse(page.url).path,
                          'focused': describe_focus()})

        def describe_focus():
            return page.evaluate(r'''() => {
                const element = document.activeElement;
                const label = element?.getAttribute('aria-label') || element?.getAttribute('placeholder') || element?.innerText || '';
                return {tag: element?.tagName, label: label.trim().replace(/\s+/g, ' ').slice(0, 130),
                        href: element?.getAttribute('href'), type: element?.getAttribute('type')};
            }''')

        def tab_to(locator, name):
            for hop in range(90):
                if locator.evaluate_all('(elements) => elements.includes(document.activeElement)'):
                    return
                if hop < 89:
                    press('Tab')
            raise AssertionError(f'Kontrolnik ni dosegljiv s Tab: {name}')

        def step(task_id, name, action):
            try:
                evidence = action()
                steps.append({'id': task_id, 'task': name, 'status': 'PASS', 'evidence': evidence, 'url': page.url})
            except Exception as error:
                steps.append({'id': task_id, 'task': name, 'status': 'FAIL', 'error': str(error), 'url': page.url})
                page.screenshot(path=str(EVIDENCE / (task_id + '-blocker.png')))
                raise
            page.screenshot(path=str(EVIDENCE / (task_id + '.png')))

        def find_path():
            link = page.get_by_role('link', name='Iskanje', exact=True)
            tab_to(link, 'Iskanje')
            press('Enter')
            page.wait_for_url('**/search')
            box = page.get_by_placeholder(re.compile('Iščite po ključnih besedah'))
            box.wait_for()
            tab_to(box, 'Iskalno polje')
            with page.expect_response(lambda response: '/api/search' in response.url and 'query=umetna+inteligenca' in response.url):
                page.keyboard.type('umetna inteligenca')
            assert box.input_value() == 'umetna inteligenca'
            result = page.locator('article').filter(has=page.get_by_role('heading', name=TARGET_TITLE, exact=True))
            result.wait_for(state='visible')
            save('iskalni-zadetek-dom.json', result.evaluate('''element => ({tag: element.tagName,
                role: element.getAttribute('role'), tabindex: element.getAttribute('tabindex'),
                focusable_descendants: Array.from(element.querySelectorAll('a,button,input,[tabindex]')).map(x => x.tagName),
                title: element.querySelector('h3')?.textContent.trim()})'''))
            tab_to(result, TARGET_TITLE)
            press('Enter')
            page.wait_for_url('**/learning-paths/up_001')
            page.get_by_role('heading', name=TARGET_TITLE, exact=True).wait_for()
            return TARGET_TITLE

        def open_assessment():
            control = page.get_by_role('button', name='Odpri vprašalnik')
            tab_to(control, 'Odpri vprašalnik')
            press('Enter')
            page.wait_for_url('**/assessment?**')
            page.get_by_role('button', name='Da', exact=True).wait_for()
            return 'Vprašalnik odprt in možnost Da je vidna'

        def answer_and_continue():
            yes = page.get_by_role('button', name='Da', exact=True)
            tab_to(yes, 'Da')
            press('Space')
            next_question = page.get_by_role('button', name=re.compile('Naslednjo'))
            tab_to(next_question, 'Naslednjo')
            press('Enter')
            page.get_by_role('heading', name='Znam prepoznati primere umetne inteligence v vsakdanjem življenju.',
                             exact=True, level=1).wait_for()
            no = page.get_by_role('button', name='Ne', exact=True)
            tab_to(no, 'Ne')
            press('Space')
            submit = page.get_by_role('button', name=re.compile('Zaključi'))
            submit.wait_for()
            assert submit.is_enabled(), 'Oddaja po izbranih odgovorih ni omogočena'
            return 'Da → naslednje vprašanje → Ne → omogočena oddaja'

        def submit_assessment():
            submit = page.get_by_role('button', name=re.compile('Zaključi'))
            tab_to(submit, 'Zaključi')
            with page.expect_response(lambda response: response.url.endswith('/api/assessments/evaluate')) as request:
                press('Enter')
            response = request.value
            assert response.status == 200, f'Oddaja je vrnila HTTP {response.status}'
            page.wait_for_url('**/learning-paths/up_001')
            return {'http_status': response.status, 'start_module_id': response.json()['start_module_id'],
                    'start_learning_unit_id': response.json()['start_learning_unit_id']}

        def access_recommendation():
            assert steps[-1].get('evidence', {}).get('start_module_id') == 'mod_001'
            title = 'Razumevanje umetne inteligence'
            control = page.get_by_role('button', name=f'Odpri podrobnosti modula {title}', exact=True)
            control.wait_for()
            tab_to(control, title)
            decoration = control.evaluate('''el => ({label:el.parentElement.innerText,
                has_position_marker: Boolean(el.parentElement.querySelector('[role="img"]'))})''')
            assert decoration['has_position_marker'] or re.search('NADALJUJ|PRIČNI', decoration['label']), decoration
            press('Enter')
            page.get_by_role('heading', name=title, exact=True).wait_for()
            return {'module': title, **decoration}

        page.goto(FRONTEND, wait_until='domcontentloaded')
        tasks = [find_path, open_assessment, answer_and_continue, submit_assessment, access_recommendation]
        names = ['Poišči in odpri učno pot', 'Odpri vprašalnik', 'Izberi odgovore in napreduj', 'Oddaj vprašalnik',
                 'Dostopi do prikazanega priporočila']
        path_opened_directly = False
        try:
            for index, (name, action) in enumerate(zip(names, tasks), 1):
                try:
                    step(f'T{index:02}', name, action)
                except Exception:
                    if index != 1:
                        raise
                    # Measure the downstream keyboard controls from a known fixture page.
                    # This navigation does not count towards T01.
                    page.goto(FRONTEND + '/learning-paths/up_001', wait_until='domcontentloaded')
                    path_opened_directly = True
        except Exception:
            for index, name in enumerate(names[len(steps):], len(steps) + 1):
                steps.append({'id': f'T{index:02}', 'task': name, 'status': 'BLOCKED'})
        finally:
            save('tipkovnica.json', {'browser': browser_info, 'viewport': [1280, 850], 'steps': steps,
                                     'path_opened_directly_after_T01': path_opened_directly, 'trace': trace})
            browser.close()
    print('Tipkovnica: ' + json.dumps(steps, ensure_ascii=False), flush=True)


def wait_ready(url, process):
    with httpx.Client(timeout=2, trust_env=False) as client:
        for _ in range(120):
            if process.poll() is not None:
                raise RuntimeError(f'Lokalna storitev je končala s kodo {process.returncode}')
            try:
                if client.get(url).status_code == 200:
                    return
            except httpx.RequestError:
                pass
            time.sleep(0.25)
    raise TimeoutError(f'Lokalna storitev ni pripravljena: {url}')


def stop_process(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def main():
    EVIDENCE.mkdir(parents=True, exist_ok=False)
    print(f'Dokazila: {EVIDENCE}', flush=True)
    save('referencni-primeri.json', {'fields': ['start_module_id', 'start_learning_unit_id'], 'cases': CASES})
    setup_database()
    env = {**os.environ, 'MONGODB_URI': MONGO_URI, 'DATABASE_NAME': DATABASE, 'PYTHONDONTWRITEBYTECODE': '1'}
    with ExitStack() as stack:
        services = [([sys.executable, '-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', '8008'],
                     SOURCE / 'backend', 'backend', API + '/learning-paths/up_001'),
                    (['node', 'node_modules/vite/bin/vite.js', 'preview', '--host', '127.0.0.1', '--port', '5173', '--strictPort'],
                     SOURCE / 'frontend', 'frontend', FRONTEND)]
        for command, cwd, name, ready in services:
            log = stack.enter_context((EVIDENCE / f'{name}.log').open('w', encoding='utf-8'))
            process = subprocess.Popen(command, cwd=cwd, env=env, stdout=log, stderr=subprocess.STDOUT)
            stack.callback(stop_process, process)
            wait_ready(ready, process)
        assess_recommendations()
        keyboard_test()


if __name__ == '__main__':
    main()
