from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager, UserManager
# Create your models here.


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, role=None):
        if not email:
            raise ValueError('El estudiante debe tener un email')
        
        email = self.normalize_email(email)
        user = self.model(email=email,role=role)
        user.set_password(password)
        user.save(using=self._db)

        return user
    
    def create_superuser(self,email,password):
        user = self.create_user(
            email=email,
            password=password,
            role='admin'
        )

        user.is_staff=True
        user.is_superuser=True
        user.save()
        return user
    
class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ('estudiante','Estudiante')
    ]

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

class EstudianteModel(models.Model):
    notas = models.IntegerField()