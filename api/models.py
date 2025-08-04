from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin

# Create your models here.
class CustomUserManager(BaseUserManager):
    def create_user(self, email, name, password=None):
        if not email:
            raise ValueError("Users must have an email address")
        email = self.normalize_email(email)
        user = self.model(email=email, name=name)
        user.set_password(password)
        user.save(using=self._db)
        return user

class CustomUser(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = CustomUserManager()
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.email

class Department(models.Model):
    departName = models.CharField(max_length=100, unique=True)
    manager = models.OneToOneField(
        'EmployeeInfo',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='manages_department'
    )

    def __str__(self):
        return self.departName

class EmployeeInfo(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    position = models.CharField(max_length=100)
    department = models.ForeignKey(
        Department, 
        on_delete=models.CASCADE,
        related_name='employees'
    )
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    joined_at = models.DateField()

    def __str__(self):
        return self.name
    
class Skill(models.Model):
    employee = models.ForeignKey(
        EmployeeInfo,
        on_delete=models.CASCADE,
        related_name='skills'
    )
    skill_name=models.CharField(max_length=100)
    proficiency = models.CharField(
        max_length=20,
        choices=[
            ('Beginner', 'Beginner'),
            ('Intermediate','Intermediate'),
            ('Advanced','Advanced'),
        ]
    )

    def __str__(self):
        return f"{self.name} ({self.proficiency})"