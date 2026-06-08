import json
import logging
import time

import requests
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseNotAllowed
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_exempt

from .forms import CodeSubmitForm, LoginForm, UserRegistrationForm
from .models import CompilationHistory

logger = logging.getLogger(__name__)

LANGUAGE_TO_JUDGE0_ID = {
    'python': 71,
    'c': 50,
    'cpp': 54,
    'java': 62,
}


# -----------------------------
# Judge0 Helpers
# -----------------------------

def get_judge0_headers():
    return {
        'Content-Type': 'application/json',
    }


def judge0_config_error():
    if not settings.JUDGE0_API_URL:
        return '❌ Judge0 API URL not configured.'
    return None


def poll_judge0_result(token, headers):
    for attempt in range(15):
        time.sleep(1)

        response = requests.get(
            f'{settings.JUDGE0_API_URL}/submissions/{token}?base64_encoded=false',
            headers=headers,
            timeout=30,
        )

        if response.status_code >= 400:
            return {
                'error': f'❌ Error retrieving results: {response.status_code}',
                'status_code': response.status_code,
            }

        result_data = response.json()
        status = result_data.get('status', {}).get('description', 'Unknown')

        if status not in ('In Queue', 'Processing'):
            return {
                'token': token,
                'status': status,
                'stdout': result_data.get('stdout') or '',
                'stderr': result_data.get('stderr') or '',
                'compile_output': result_data.get('compile_output') or '',
                'time': result_data.get('time'),
                'memory': result_data.get('memory'),
            }

    return {
        'error': '⏱️ Judge0 timeout. Try again.',
        'status_code': 408,
    }


def submit_code_to_judge0(language_id, code):
    headers = get_judge0_headers()

    payload = {
        'language_id': language_id,
        'source_code': code,
    }

    response = requests.post(
        f'{settings.JUDGE0_API_URL}/submissions?base64_encoded=false&wait=false',
        json=payload,
        headers=headers,
        timeout=30,
    )

    if response.status_code >= 400:
        return {
            'error': f'❌ API Error {response.status_code}: {response.text}',
            'status_code': response.status_code,
        }

    result = response.json()
    token = result.get('token')

    if not token:
        return {
            'error': '❌ Failed to get submission token.',
            'status_code': 500,
        }

    return poll_judge0_result(token, headers)


def parse_json_request_body(request):
    if request.content_type == 'application/json':
        try:
            return json.loads(request.body.decode('utf-8'))
        except Exception:
            return None

    return request.POST


# -----------------------------
# Authentication Views
# -----------------------------

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()

            messages.success(request, 'Registration successful.')
            return redirect('login')

    else:
        form = UserRegistrationForm()

    return render(request, 'compilersapp/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = LoginForm(request=request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            return redirect('dashboard')

    else:
        form = LoginForm()

    return render(request, 'compilersapp/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


# Dashboard
# -----------------------------

@login_required
def dashboard_view(request):
    history = CompilationHistory.objects.filter(user=request.user)[:5]

    return render(
        request,
        'compilersapp/dashboard.html',
        {'history': history}
    )


# Compiler View
# -----------------------------

@login_required
def compiler_view(request):
    output = ''
    error = ''

    form = CodeSubmitForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():

        language = form.cleaned_data['language']
        code = form.cleaned_data['code']

        language_id = LANGUAGE_TO_JUDGE0_ID.get(language, 71)

        config_error = judge0_config_error()

        if config_error:
            error = config_error

        else:
            try:
                logger.info(f'Running {language} code')

                result = submit_code_to_judge0(language_id, code)

                if result.get('error'):
                    error = result['error']

                else:
                    output = result.get('stdout', '')
                    stderr = result.get('stderr', '')
                    compile_output = result.get('compile_output', '')
                    status = result.get('status', '')

                    if compile_output:
                        error = f'Compile Error:\n{compile_output}'

                    elif stderr:
                        error = f'Runtime Error:\n{stderr}'

                    elif not output:
                        error = status or 'No output returned.'

            except requests.exceptions.Timeout:
                error = '❌ Request timeout.'

            except requests.exceptions.ConnectionError:
                error = '❌ Could not connect to Judge0 API.'

            except Exception as exc:
                logger.exception(exc)
                error = f'❌ Unexpected error: {str(exc)}'

        CompilationHistory.objects.create(
            user=request.user,
            language=language,
            code=code,
            output=output,
            error=error,
        )

    return render(
        request,
        'compilersapp/compiler.html',
        {
            'form': form,
            'output': output,
            'error': error,
        }
    )


# API Endpoints
# -----------------------------

def judge_api_languages(request):
    return JsonResponse({
        'languages': LANGUAGE_TO_JUDGE0_ID
    })


@csrf_exempt
def judge_api_submit(request):

    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    payload = parse_json_request_body(request)

    if payload is None:
        return JsonResponse({
            'error': 'Invalid JSON payload.'
        }, status=400)

    language = payload.get('language')
    code = payload.get('code')

    if not language or not code:
        return JsonResponse({
            'error': 'language and code are required.'
        }, status=400)

    language_id = LANGUAGE_TO_JUDGE0_ID.get(language)

    if not language_id:
        return JsonResponse({
            'error': f'Unsupported language: {language}'
        }, status=400)

    result = submit_code_to_judge0(language_id, code)

    if result.get('error'):
        return JsonResponse(
            {'error': result['error']},
            status=result.get('status_code', 400)
        )

    return JsonResponse(result)


def judge_api_result(request, token):

    if request.method != 'GET':
        return HttpResponseNotAllowed(['GET'])

    headers = get_judge0_headers()

    result = poll_judge0_result(token, headers)

    if result.get('error'):
        return JsonResponse(
            {'error': result['error']},
            status=result.get('status_code', 400)
        )

    return JsonResponse(result)