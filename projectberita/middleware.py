# visitorlog/middleware.py
import logging
import uuid
from datetime import timedelta

from django.utils.timezone import now
from django.contrib.gis.geoip2 import GeoIP2
from website.models import VisitorLog
from django.urls import reverse
from django.shortcuts import redirect
from django.contrib import messages

logger = logging.getLogger(__name__)

class VisitorLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        allowed_url=[reverse('berita:data-berita-user'),
                    reverse('berita:tambah-kategori'), 
                    reverse('berita:hapus-kategori'),
                    reverse('berita:hapus-berita'),
                    reverse('berita:upload_gambar'),
                    reverse('berita:edit-berita-user'),
                    reverse('berita:hapus-berita-user'),
                    reverse('berita:publish-berita'),
                    reverse('berita:unpublish-berita'),
                    reverse('berita:data-berita-all'),
                    reverse('berita:hapus-galery'),
                    reverse('berita:edit-galery'),
                    reverse('website:form-kontak'),
                    reverse('website:edit-user'),
                    reverse('website:edit-password-user'),
                    reverse('website:edit-user'),
                    reverse('website:user-all'),
                    reverse('website:profile'),
                    reverse('website:edit-header'),
                    reverse('website:edit-logo'),
                    ]
        if not request.user.is_authenticated and request.path in allowed_url:
            messages.error(request, "Anda belum login.")
            return redirect('/')
        
        # Abaikan path selain halaman utama
        
        if request.path != '/':
            return response

        # Cek apakah sudah ada cookie visitor_id
        visitor_id = request.COOKIES.get('visitor_id')
        if not visitor_id:
            visitor_id = str(uuid.uuid4())  # buat ID baru
            response.set_cookie('visitor_id', visitor_id, max_age=60 * 60 * 24 * 365)  # 1 tahun

        ip = self.get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        referer = request.META.get('HTTP_REFERER', '')
        path = request.path

        # Hitung kunjungan dari visitor_id
        visit_count = VisitorLog.objects.filter(visitor_id=visitor_id).count()
        request.visit_count = visit_count + 1

        # GeoIP lookup
        if ip.startswith('127.') or ip.startswith('192.168.') or ip.startswith('10.') or ip.startswith('172.'):
            country, city = 'Local Network', 'Localhost'
        else:
            try:
                g = GeoIP2()
                geo_data = g.city(ip)
                country = geo_data.get("country_name", "")
                city = geo_data.get("city", "")
            except Exception as e:
                logger.warning(f"[GeoIP] Lookup failed for IP {ip}: {e}")
                country = None
                city = None

        # Cek apakah sudah dicatat dalam 5 menit terakhir
        recent_threshold = now() - timedelta(minutes=5)
        already_logged = VisitorLog.objects.filter(
            visitor_id=visitor_id,
            path=path,
            timestamp__gte=recent_threshold
        ).exists()

        if not already_logged:
            VisitorLog.objects.create(
                visitor_id=visitor_id,
                ip_address=ip,
                user_agent=user_agent,
                path=path,
                referer=referer,
                country=country,
                city=city,
                timestamp=now()
            )
            logger.info(f"[VisitorLog] New visitor: visitor_id={visitor_id}, IP={ip}, City={city}, Country={country}")

        return response

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '')
        return ip
