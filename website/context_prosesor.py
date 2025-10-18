from website.models import *

import random
def editHeader(request):
    try:
        footer = EditHeader.objects.filter(status = True).latest('tanggal')
    except EditHeader.DoesNotExist:
        footer = None
        
    try:
        logo = EditHeader.objects.filter(status = False).latest('tanggal')
    except EditHeader.DoesNotExist:
        logo = None
        
    try:
        profile = ProfileUser.objects.get(user__id = request.user.id)
    except ProfileUser.DoesNotExist:
        profile = None
        
    try:
        kontak = Kontak.objects.latest('tanggal')
    except Kontak.DoesNotExist:
        kontak = None
        
    try:
        nama_lembaga = Lembaga.objects.all()
    except Lembaga.DoesNotExist:
        nama_lembaga = None
        
    try:
        nama_banom = Banom.objects.all()
    except Banom.DoesNotExist:
        nama_banom = None
        
    try:
        nama_ranting = Ranting.objects.all()
    except Ranting.DoesNotExist:
        nama_ranting = None
    acak = random.randint(1,10000)
    return {
        'logo':logo,
        'profile':profile,
        'acak': acak,
        'kontak':kontak,
        'footer':footer,
        'lembaga':nama_lembaga,
        'banom':nama_banom,
        'ranting':nama_ranting
    }