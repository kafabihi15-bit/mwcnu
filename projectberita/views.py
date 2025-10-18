from django.shortcuts import render

# views.py
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import os

@csrf_exempt
def upload_image(request):
    if request.method == 'POST' and request.FILES.get('upload'):
        upload = request.FILES['upload']
        file_name = upload.name
        save_path = os.path.join('media/uploads/', file_name)

        with open(save_path, 'wb+') as f:
            for chunk in upload.chunks():
                f.write(chunk)

        url = f'/media/uploads/{file_name}'
        return JsonResponse({'url': url})
    
    return JsonResponse({'error': 'Invalid request'}, status=400)
