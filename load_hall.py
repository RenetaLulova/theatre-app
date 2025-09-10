# load_hall.py
import os, json, django

# Задаваме settings и стартираме Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'theater_project.settings')
django.setup()

from theater_app.models import Hall, Seat

# Чете се JSON-а
path = 'D:/UNI/TheaterProject/hall_layout.json'
with open(path, encoding='utf-8') as f:
    data = json.load(f)

# Създава се Hall и местата
hall = Hall.objects.create(
    name=data['hall_name'],
    capacity=len(data['seats']),
    layout_json=data
)
for s in data['seats']:
    Seat.objects.create(hall=hall, row=s['row'], number=s['number'])

print(f"✅ Създадохме залата {hall.name} с {hall.seats.count()} места")
