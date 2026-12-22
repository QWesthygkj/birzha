import datetime
import decimal
import json
import jwt
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from werkzeug.security import generate_password_hash, check_password_hash

from .models import (
    City, User, Vacancy, VacancySkill, Resume, Application, ApplicationStatusHistory
)

JWT_SECRET = 'birzha-secret-2026'
JWT_ALG = 'HS256'
JWT_TTL_HOURS = 12


def default_json(o):
    if isinstance(o, decimal.Decimal):
        return float(o)
    if isinstance(o, (datetime.datetime, datetime.date)):
        return o.isoformat()
    return str(o)


def ok(data, status=200):
    return JsonResponse(
        data, safe=False, status=status,
        json_dumps_params={'default': default_json, 'ensure_ascii': False}
    )


def make_token(user):
    payload = {
        'sub': int(user.id),
        'role': user.role,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=JWT_TTL_HOURS),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)


def get_auth_user(request):
    auth = request.headers.get('Authorization', '')
    if not auth.startswith('Bearer '):
        return None
    token = auth.split(' ', 1)[1]
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
    except jwt.PyJWTError:
        return None
    return User.objects.filter(id=payload['sub']).first()


@csrf_exempt
def register(request):
    if request.method != 'POST':
        return ok({'error': 'method not allowed'}, 405)
    data = json.loads(request.body.decode('utf-8') or '{}')
    email = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''
    name = (data.get('name') or '').strip()
    role = data.get('role') or 'seeker'
    phone = data.get('phone')
    city_name = data.get('city')

    if not email or not password or not name:
        return ok({'error': 'email, password, name required'}, 400)
    if role not in ('seeker', 'employer'):
        return ok({'error': 'bad role'}, 400)
    if User.objects.filter(email=email).exists():
        return ok({'error': 'email taken'}, 409)

    city = City.objects.filter(name=city_name).first() if city_name else None
    now = timezone.now()
    user = User.objects.create(
        email=email,
        password_hash=generate_password_hash(password),
        role=role,
        name=name,
        phone=phone,
        city=city,
        created_at=now,
        updated_at=now,
    )
    token = make_token(user)
    return ok({
        'token': token,
        'user': {'id': user.id, 'role': user.role, 'name': user.name, 'email': user.email},
    }, 201)


@csrf_exempt
def login(request):
    if request.method != 'POST':
        return ok({'error': 'method not allowed'}, 405)
    data = json.loads(request.body.decode('utf-8') or '{}')
    email = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''
    user = User.objects.filter(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        return ok({'error': 'invalid credentials'}, 401)
    token = make_token(user)
    return ok({
        'token': token,
        'user': {'id': user.id, 'role': user.role, 'name': user.name, 'email': user.email},
    })


def me(request):
    user = get_auth_user(request)
    if not user:
        return ok({'error': 'no token'}, 401)
    return ok({'id': user.id, 'role': user.role, 'name': user.name, 'email': user.email, 'phone': user.phone})


def vacancies(request):
    qs = Vacancy.objects.filter(status='active').select_related('company', 'city').order_by('-created_at')
    q = (request.GET.get('q') or '').strip()
    city = (request.GET.get('city') or '').strip()
    salary = int(request.GET.get('salary') or 0)
    remote = request.GET.get('remote') == '1'
    exp = request.GET.get('exp')
    etype = request.GET.get('type')

    if q:
        qs = qs.filter(title__icontains=q)
    if city:
        qs = qs.filter(city__name=city)
    if remote:
        qs = qs.filter(remote=True)
    if exp:
        qs = qs.filter(experience_level=exp)
    if etype:
        qs = qs.filter(employment_type=etype)

    result = []
    for v in qs[:100]:
        if salary and max(float(v.salary_from or 0), float(v.salary_to or 0)) < salary:
            continue
        result.append({
            'id': v.id,
            'title': v.title,
            'salary_from': v.salary_from,
            'salary_to': v.salary_to,
            'remote': v.remote,
            'employment_type': v.employment_type,
            'experience_level': v.experience_level,
            'urgent': v.urgent,
            'featured': v.featured,
            'views': v.views,
            'company_name': v.company.name if v.company else None,
            'city_name': v.city.name if v.city else None,
        })
    return ok(result)


def vacancy_detail(request, vid):
    v = Vacancy.objects.filter(id=vid).select_related('company', 'city').first()
    if not v:
        return ok({'error': 'not found'}, 404)
    skills = list(VacancySkill.objects.filter(vacancy_id=vid).values_list('skill', flat=True))
    return ok({
        'id': v.id,
        'title': v.title,
        'salary_from': v.salary_from,
        'salary_to': v.salary_to,
        'remote': v.remote,
        'employment_type': v.employment_type,
        'experience_level': v.experience_level,
        'description': v.description,
        'requirements': v.requirements,
        'benefits': v.benefits,
        'urgent': v.urgent,
        'featured': v.featured,
        'views': v.views,
        'status': v.status,
        'company_name': v.company.name if v.company else None,
        'city_name': v.city.name if v.city else None,
        'skills': skills,
    })


@csrf_exempt
def create_application(request):
    user = get_auth_user(request)
    if not user:
        return ok({'error': 'no token'}, 401)
    if user.role != 'seeker':
        return ok({'error': 'only seeker'}, 403)
    data = json.loads(request.body.decode('utf-8') or '{}')
    vid = data.get('vacancy_id')
    cover = (data.get('cover_letter') or '').strip()
    if not vid:
        return ok({'error': 'vacancy_id required'}, 400)

    resume = Resume.objects.filter(user_id=user.id).first()
    if not resume:
        return ok({'error': 'no resume'}, 400)
    vac = Vacancy.objects.filter(id=vid).first()
    if not vac:
        return ok({'error': 'vacancy not found'}, 404)

    now = timezone.now()
    try:
        app_obj = Application.objects.create(
            vacancy=vac,
            resume=resume,
            seeker=user,
            employer=vac.employer,
            cover_letter=cover,
            status='new',
            created_at=now,
            updated_at=now,
        )
        ApplicationStatusHistory.objects.create(application=app_obj, status='new', changed_at=now)
    except Exception as e:
        return ok({'error': str(e)}, 400)
    return ok({'id': app_obj.id, 'status': app_obj.status}, 201)


def my_applications(request):
    user = get_auth_user(request)
    if not user:
        return ok({'error': 'no token'}, 401)
    apps = Application.objects.filter(seeker_id=user.id).select_related('vacancy', 'vacancy__company').order_by('-created_at')
    result = []
    for a in apps:
        result.append({
            'id': a.id,
            'vacancy_id': a.vacancy_id,
            'status': a.status,
            'created_at': a.created_at,
            'updated_at': a.updated_at,
            'vacancy_title': a.vacancy.title if a.vacancy else None,
            'salary_from': a.vacancy.salary_from if a.vacancy else None,
            'salary_to': a.vacancy.salary_to if a.vacancy else None,
            'company_name': a.vacancy.company.name if a.vacancy and a.vacancy.company else None,
        })
    return ok(result)


def vacancy_applications(request, vid):
    user = get_auth_user(request)
    if not user:
        return ok({'error': 'no token'}, 401)
    apps = Application.objects.filter(vacancy_id=vid).select_related('seeker', 'resume').order_by('-created_at')
    result = []
    for a in apps:
        result.append({
            'id': a.id,
            'status': a.status,
            'cover_letter': a.cover_letter,
            'created_at': a.created_at,
            'seeker_name': a.seeker.name if a.seeker else None,
            'resume_title': a.resume.title if a.resume else None,
        })
    return ok(result)


@csrf_exempt
def change_status(request, aid):
    user = get_auth_user(request)
    if not user:
        return ok({'error': 'no token'}, 401)
    if user.role != 'employer':
        return ok({'error': 'only employer'}, 403)
    if request.method != 'PATCH':
        return ok({'error': 'method not allowed'}, 405)
    data = json.loads(request.body.decode('utf-8') or '{}')
    status = (data.get('status') or '').lower()
    if status not in ('new', 'viewed', 'invited', 'rejected'):
        return ok({'error': 'bad status'}, 400)
    now = timezone.now()
    updated = Application.objects.filter(id=aid).update(status=status, updated_at=now)
    if not updated:
        return ok({'error': 'not found'}, 404)
    ApplicationStatusHistory.objects.create(application_id=aid, status=status, changed_at=now)
    return ok({'ok': True})
