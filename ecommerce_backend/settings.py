import os

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('DATABASE_NAME', 'ecommerce'),
        'USER': os.environ.get('DATABASE_USER', 'djangouserone'),
        'PASSWORD': os.environ.get('DATABASE_PASSWORD', 'Django@1234'),
        'HOST': os.environ.get('DATABASE_HOST', '127.0.0.1'),
        'PORT': '3306',
    }
}
