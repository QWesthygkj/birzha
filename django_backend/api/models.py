from django.db import models


class City(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=120)
    region = models.CharField(max_length=120, null=True, blank=True)
    created_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'cities'


class Company(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=180)
    logo = models.CharField(max_length=20, null=True, blank=True)
    industry = models.CharField(max_length=120, null=True, blank=True)
    size = models.CharField(max_length=40, null=True, blank=True)
    founded = models.IntegerField(null=True, blank=True)
    website = models.CharField(max_length=254, null=True, blank=True)
    city = models.ForeignKey(City, on_delete=models.DO_NOTHING, db_column='city_id', null=True, blank=True)
    address = models.CharField(max_length=300, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=1)
    reviews_count = models.IntegerField()
    created_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'companies'


class User(models.Model):
    id = models.BigAutoField(primary_key=True)
    email = models.CharField(max_length=254, unique=True)
    password_hash = models.TextField()
    role = models.CharField(max_length=20)
    name = models.CharField(max_length=180)
    phone = models.CharField(max_length=40, null=True, blank=True)
    city = models.ForeignKey(City, on_delete=models.DO_NOTHING, db_column='city_id', null=True, blank=True)
    company = models.ForeignKey(Company, on_delete=models.DO_NOTHING, db_column='company_id', null=True, blank=True)
    position = models.CharField(max_length=120, null=True, blank=True)
    created_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'users'


class Vacancy(models.Model):
    id = models.BigAutoField(primary_key=True)
    company = models.ForeignKey(Company, on_delete=models.DO_NOTHING, db_column='company_id')
    employer = models.ForeignKey(User, on_delete=models.DO_NOTHING, db_column='employer_id', related_name='vacancies')
    title = models.CharField(max_length=200)
    salary_from = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    salary_to = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    city = models.ForeignKey(City, on_delete=models.DO_NOTHING, db_column='city_id', null=True, blank=True)
    remote = models.BooleanField()
    employment_type = models.CharField(max_length=20)
    experience_level = models.CharField(max_length=20)
    description = models.TextField()
    requirements = models.TextField()
    benefits = models.TextField(null=True, blank=True)
    urgent = models.BooleanField()
    featured = models.BooleanField()
    views = models.IntegerField()
    status = models.CharField(max_length=20)
    created_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'vacancies'


class VacancySkill(models.Model):
    vacancy = models.ForeignKey(Vacancy, on_delete=models.DO_NOTHING, db_column='vacancy_id', primary_key=True)
    skill = models.CharField(max_length=80)

    class Meta:
        managed = False
        db_table = 'vacancy_skills'


class Resume(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.DO_NOTHING, db_column='user_id', related_name='resumes')
    title = models.CharField(max_length=200)
    city = models.ForeignKey(City, on_delete=models.DO_NOTHING, db_column='city_id', null=True, blank=True)
    salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    experience_years = models.IntegerField()
    education = models.TextField(null=True, blank=True)
    about = models.TextField(null=True, blank=True)
    employment_type = models.CharField(max_length=20)
    availability = models.CharField(max_length=60, null=True, blank=True)
    created_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'resumes'


class Application(models.Model):
    id = models.BigAutoField(primary_key=True)
    vacancy = models.ForeignKey(Vacancy, on_delete=models.DO_NOTHING, db_column='vacancy_id')
    resume = models.ForeignKey(Resume, on_delete=models.DO_NOTHING, db_column='resume_id')
    seeker = models.ForeignKey(User, on_delete=models.DO_NOTHING, db_column='seeker_id', related_name='applications_as_seeker')
    employer = models.ForeignKey(User, on_delete=models.DO_NOTHING, db_column='employer_id', related_name='applications_as_employer')
    cover_letter = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=20)
    created_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'applications'


class ApplicationStatusHistory(models.Model):
    id = models.BigAutoField(primary_key=True)
    application = models.ForeignKey(Application, on_delete=models.DO_NOTHING, db_column='application_id')
    status = models.CharField(max_length=20)
    changed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'application_status_history'
