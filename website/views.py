from django.shortcuts import render, redirect
import random
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib.auth.hashers import check_password
from django.core.paginator import Paginator
from django.template.loader import render_to_string
from django.http import JsonResponse
from django.db.models import Q, Count
from django.contrib.auth import update_session_auth_hash
import json
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt

# import modul internal
from website.forms import *
from website.models import *


# register user sudah
# editheader sudah
# berita sudah
# profiel user sudah
# authentication user belum juga. sebagian sudah
# data user keseluruhan sudah
# Aksi di data user sudah
# Aksi untuk tulusan user sudah
# tentang website (tampilannya sudah) (form tentang websitenya belum)
# hapus pesan
def hapusPesan(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    if request.method == "POST":
        id_jason = json.loads(request.body)
        id = int(id_jason["id"])
        try:
            berita = Pesan.objects.get(id=id)
            berita.delete()
            return JsonResponse(
                {"success": True, "messages": "Berita berhasil dihapus."}
            )
        except Pesan.DoesNotExist:
            return JsonResponse(
                {"success": False, "messages": "Berita tidak di temukan."}
            )
# form pesan
def pesanForm(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    # --- Ambil ID dari GET atau SESSION ---
    idBeritaLembaga = request.GET.get("id") or request.session.get("idberita")

    if idBeritaLembaga is None:
        return JsonResponse(
            {"success": False, "message": "ID berita tidak ditemukan."}, status=400
        )

    try:
        idBeritaLembaga = int(idBeritaLembaga)
    except ValueError:
        return JsonResponse(
            {"success": False, "message": "ID berita tidak valid."}, status=400
        )

    # Simpan ID ke session agar POST bisa tetap pakai
    request.session["idberita"] = idBeritaLembaga

    # --- Ambil data berita ---
    try:
        berita = Pesan.objects.get(id=idBeritaLembaga)
    except Konsultasi.DoesNotExist:
        return JsonResponse(
            {"success": False, "message": "Data berita tidak ditemukan."}, status=404
        )

    # --- Buat form sesuai method ---
    if request.method == "POST":
        form = PesanForm(request.POST, request.FILES, instance=berita)
        if form.is_valid():
            form_save = form.save(commit=False)
            form_save.user = request.user
            form_save.save()
            return JsonResponse(
                {"success": True, "message": "Berita berhasil diperbarui."}
            )
        else:
            # Ambil error pertama untuk ditampilkan
            err_msg = list(form.errors.values())[0][0]
            return JsonResponse({"success": False, "message": err_msg})
    else:
        form = PesanForm(instance=berita)

    # --- Render halaman edit ---
    content = {
        "status_id": "form-pesan",
        "form": form,
        "statusForm": "update",
        "urlForm": "/form/pesan/user/",
        "title": "Form Pesan",
        "urldata": "dashboard / Lembaga / Form Pesan /",
        'edit':True,
        'data':berita
    }
    return render(request, "dashboard/form-pesan.html", content)
def dataPesan(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    countBerita = Pesan.objects.count()
    berita_lembaga = Pesan.objects.order_by("-tanggal")
    pagination = Paginator(berita_lembaga, 30)
    page_number = request.GET.get("page")
    page_obj = pagination.get_page(page_number)
    content = {
        "countBerita": countBerita,
        "page_obj": page_obj,
        "urldata": "dashboard / lembaga / data pesan /",
        "info": "pesan",
    }
    return render(request, "dashboard/pesan.html", content)
def hapusKonsultasi(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    if request.method == "POST":
        id_jason = json.loads(request.body)
        id = int(id_jason["id"])
        try:
            berita = Konsultasi.objects.get(id=id)
            berita.delete()
            return JsonResponse(
                {"success": True, "messages": "Berita berhasil dihapus."}
            )
        except Konsultasi.DoesNotExist:
            return JsonResponse(
                {"success": False, "messages": "Berita tidak di temukan."}
            )
def editKonsultasi(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    # --- Ambil ID dari GET atau SESSION ---
    idBeritaLembaga = request.GET.get("id") or request.session.get("idberita")

    if idBeritaLembaga is None:
        return JsonResponse(
            {"success": False, "message": "ID berita tidak ditemukan."}, status=400
        )

    try:
        idBeritaLembaga = int(idBeritaLembaga)
    except ValueError:
        return JsonResponse(
            {"success": False, "message": "ID berita tidak valid."}, status=400
        )

    # Simpan ID ke session agar POST bisa tetap pakai
    request.session["idberita"] = idBeritaLembaga

    # --- Ambil data berita ---
    try:
        berita = Konsultasi.objects.get(id=idBeritaLembaga)
    except Konsultasi.DoesNotExist:
        return JsonResponse(
            {"success": False, "message": "Data berita tidak ditemukan."}, status=404
        )

    # --- Buat form sesuai method ---
    if request.method == "POST":
        form = FormKonsultasi(request.POST, request.FILES, instance=berita)
        if form.is_valid():
            form_save = form.save(commit=False)
            form_save.user = request.user
            form_save.save()
            return JsonResponse(
                {"success": True, "message": "Berita berhasil diperbarui."}
            )
        else:
            # Ambil error pertama untuk ditampilkan
            err_msg = list(form.errors.values())[0][0]
            return JsonResponse({"success": False, "message": err_msg})
    else:
        form = FormKonsultasi(instance=berita)

    status_form = berita if True else False
    # --- Render halaman edit ---
    content = {
        "status_id": "form-konsultasi",
        "form": form,
        "statusForm": "update",
        "urlForm": "/edit/konsultasi/",
        "title": "Form Konsultasi",
        "urldata": "dashboard / Lembaga / Form Konsultasi",
        'edit':status_form,
        'data':berita
    }
    return render(request, "website/form_konsultasi.html", content)


def dataKonsultasi(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    countBerita = Konsultasi.objects.count()
    berita_lembaga = Konsultasi.objects.order_by("-tanggal")
    pagination = Paginator(berita_lembaga, 30)
    page_number = request.GET.get("page")
    page_obj = pagination.get_page(page_number)
    content = {
        "countBerita": countBerita,
        "page_obj": page_obj,
        "urldata": "dashboard / lembaga / data konsultas /",
        "info": "konsultasi",
    }
    return render(request, "dashboard/kajian/data-konsultasi.html", content)


def formKonsultasi5(request):
    if request.method == "POST":
        form = FormKonsultasi(request.POST)
        if form.is_valid():
            form.save()
            
            if not request.headers.get("x-requested-with") == "XMLHttpRequest":
                messages.success(request, "Pesan/Pertanyaan anda berhasil disimpan.")
                return redirect("/form/konsultasi/")

            return JsonResponse(
                {"success": True, "message": "Pesan/Pertanyaan anda berhasil disimpan."}
            )
        else:
            first_error = list(form.errors.values())[0].as_text()
            return JsonResponse(
                {
                    "success": False,
                    "message": f"Data gagal disimpan. Detail: {first_error.strip()}",
                }
            )
    form = FormKonsultasi()
    content = {
        "form": form,
        "title": "Form Konsultasi",
        "urldata": "dashboard / Lembaga / Form Konsultasi",
        "urlForm": "/form/konsultasi/",
        "status_id": "formKonsultasi",
        "statusForm": "form_konsultasi",
    }
    return render(request, "website/form_konsultasi.html", content)


def beritaRantingAll(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    newBerita = BeritaRanting.objects.latest("tanggal")
    kategori_berita = Ranting.objects.all()

    berita = BeritaRanting.objects.exclude(id=newBerita.id).order_by("-tanggal")
    paginator = Paginator(berita, 30)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    content = {
        "newBerita": newBerita,
        "kategori_berita": kategori_berita,
        "page_obj": page_obj,
    }
    return render(request, "dashboard/lembaga/berita-lembaga.html", content)


def detailBeritaRanting(request):
    id_berita = int(request.GET.get("idBerita"))
    try:
        berita = BeritaRanting.objects.get(id=id_berita)
        berita_lain = BeritaRanting.objects.order_by("-tanggal")[:5]
        lembaga_lain = Ranting.objects.all()
    except BeritaRanting.DoesNotExist:
        pass
    content = {
        "berita": berita,
        "beritaLain": berita_lain,
        "kategoriLain": lembaga_lain,
        "info": "ranting",
    }
    return render(request, "dashboard/lembaga/detail-berita-lembaga.html", content)


def detailRanting(request):
    kategori_lembaga = request.GET.get("ktg")
    last_berita = None
    try:
        kategori_obj = Ranting.objects.get(nama_lembaga=kategori_lembaga)
    except Ranting.DoesNotExist:
        kategori_obj = None

    if kategori_obj:
        berita_lembaga = BeritaRanting.objects.filter(kategori=kategori_obj).order_by(
            "-tanggal"
        )[:4]

        if berita_lembaga:
            last_berita = berita_lembaga[0]
    else:
        berita_lembaga = None

    content = {
        "nama_lembaga": kategori_lembaga,
        "berita_lembaga": berita_lembaga,
        "nama": kategori_lembaga,
        "berita": berita_lembaga,
        "last_berita": last_berita,
        "kategori_obj": kategori_obj,
        "info": "ranting",
    }

    return render(request, "dashboard/lembaga/detail-lembaga.html", content)


def hapusBeritaRanting(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    if request.method == "POST":
        id_jason = json.loads(request.body)
        id = int(id_jason["id"])
        try:
            berita = BeritaRanting.objects.get(id=id)
            berita.delete()
            return JsonResponse(
                {"success": True, "messages": "Berita berhasil dihapus."}
            )
        except BeritaRanting.DoesNotExist:
            return JsonResponse(
                {"success": False, "messages": "Berita tidak di temukan."}
            )


def editBeritaRanting(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    # --- Ambil ID dari GET atau SESSION ---
    idBeritaLembaga = request.GET.get("id") or request.session.get("idberita")

    if idBeritaLembaga is None:
        return JsonResponse(
            {"success": False, "message": "ID berita tidak ditemukan."}, status=400
        )

    try:
        idBeritaLembaga = int(idBeritaLembaga)
    except ValueError:
        return JsonResponse(
            {"success": False, "message": "ID berita tidak valid."}, status=400
        )

    # Simpan ID ke session agar POST bisa tetap pakai
    request.session["idberita"] = idBeritaLembaga

    # --- Ambil data berita ---
    try:
        berita = BeritaRanting.objects.get(id=idBeritaLembaga)
    except BeritaRanting.DoesNotExist:
        return JsonResponse(
            {"success": False, "message": "Data berita tidak ditemukan."}, status=404
        )

    # --- Buat form sesuai method ---
    if request.method == "POST":
        form = FormBeritaRanting(request.POST, request.FILES, instance=berita)
        if form.is_valid():
            form_save = form.save(commit=False)
            form_save.user = request.user
            form_save.save()
            return JsonResponse(
                {"success": True, "message": "Berita berhasil diperbarui."}
            )
        else:
            # Ambil error pertama untuk ditampilkan
            err_msg = list(form.errors.values())[0][0]
            return JsonResponse({"success": False, "message": err_msg})
    else:
        form = FormBeritaRanting(instance=berita)

    # --- Render halaman edit ---
    content = {
        "status_id": "form-berita",
        "form": form,
        "statusForm": "update",
        "urlForm": "/edit/data/berita/ranting/",
        "title": "Form Berita Rantin",
        "urldata": "dashboard / Lembaga / Form Berita Banom",
    }
    return render(request, "dashboard/lembaga/form_berita_lembaga.html", content)


def data_berita_ranting(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    countBerita = BeritaRanting.objects.count()
    berita_lembaga = BeritaRanting.objects.order_by("-tanggal")
    pagination = Paginator(berita_lembaga, 30)
    page_number = request.GET.get("page")
    page_obj = pagination.get_page(page_number)
    content = {
        "countBerita": countBerita,
        "page_obj": page_obj,
        "urldata": "dashboard / lembaga / data-berita-ranting /",
        "info": "ranting",
    }
    return render(request, "dashboard/lembaga/data-berita-lembaga.html", content)


def namaKategoriRanting(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")
    form = FormRanting()

    if request.method == "POST":
        form = FormRanting(request.POST)
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True, "message": "Berhasil disimpan."})
        else:
            for err in list(form.errors.values()):
                return JsonResponse({"success": False, "message": err})

    content = {
        "form": form,
        "title": "Form Ranting",
        "urlForm": "/form/nama/ranting/",
        "status_id": "form-ranting",
        "urldata": "dashboard / lembaga / form-nama-ranting /",
    }
    return render(request, "dashboard/lembaga/form-lembaga.html", content)


# berita Banom
@csrf_exempt  # hanya jika kamu mengirim via fetch tanpa CSRF (tapi sebaiknya tetap kirim token di header)
def beritaRanting(request):
    if request.method == "POST":
        form = FormBeritaRanting(request.POST, request.FILES)

        # Ambil aksi tombol yang ditekan: 'simpan' atau 'publish'
        aksi = request.POST.get("aksi")

        if form.is_valid():
            berita = form.save(commit=False)
            berita.user = request.user

            # Set status berdasarkan tombol
            if aksi == "publish":
                berita.status = True
            else:
                berita.status = False

            berita.save()

            return JsonResponse(
                {
                    "success": True,
                    "message": f"Berita berhasil {'dipublish' if aksi == 'publish' else 'disimpan'}.",
                }
            )
        else:
            return JsonResponse({"success": False, "messages": form.errors})

    # GET request (tampilkan form)
    form = FormBeritaRanting()
    content = {
        "form": form,
        "title": "Form Berita Ranting",
        "urldata": "dashboard / Lembaga / Form Berita Ranting",
        "urlForm": "/form/berita/ranting/",
        "status_id": "form-berita-ranting",
        "statusForm": "form-Ranting",
    }
    return render(request, "dashboard/lembaga/form_berita_lembaga.html", content)


# data pesan di dashboard belum
def hapusBeritaBanom(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    if request.method == "POST":
        id_jason = json.loads(request.body)
        id = int(id_jason["id"])
        try:
            berita = BeritaBanom.objects.get(id=id)
            berita.delete()
            return JsonResponse(
                {"success": True, "messages": "Berita berhasil dihapus."}
            )
        except BeritaBanom.DoesNotExist:
            return JsonResponse(
                {"success": False, "messages": "Berita tidak di temukan."}
            )


def editBeritaBanom(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    # --- Ambil ID dari GET atau SESSION ---
    idBeritaLembaga = request.GET.get("id") or request.session.get("idberita")

    if idBeritaLembaga is None:
        return JsonResponse(
            {"success": False, "message": "ID berita tidak ditemukan."}, status=400
        )

    try:
        idBeritaLembaga = int(idBeritaLembaga)
    except ValueError:
        return JsonResponse(
            {"success": False, "message": "ID berita tidak valid."}, status=400
        )

    # Simpan ID ke session agar POST bisa tetap pakai
    request.session["idberita"] = idBeritaLembaga

    # --- Ambil data berita ---
    try:
        berita = BeritaBanom.objects.get(id=idBeritaLembaga)
    except BeritaBanom.DoesNotExist:
        return JsonResponse(
            {"success": False, "message": "Data berita tidak ditemukan."}, status=404
        )

    # --- Buat form sesuai method ---
    if request.method == "POST":
        form = FormBeritaBanom(request.POST, request.FILES, instance=berita)
        if form.is_valid():
            form_save = form.save(commit=False)
            form_save.user = request.user
            form_save.save()
            return JsonResponse(
                {"success": True, "message": "Berita berhasil diperbarui."}
            )
        else:
            # Ambil error pertama untuk ditampilkan
            err_msg = list(form.errors.values())[0][0]
            return JsonResponse({"success": False, "message": err_msg})
    else:
        form = FormBeritaBanom(instance=berita)

    # --- Render halaman edit ---
    content = {
        "status_id": "form-berita",
        "form": form,
        "statusForm": "update",
        "urlForm": "/edit/data/berita/banom/",
        "title": "Form Berita Banom",
        "urldata": "dashboard / Lembaga / Form Berita Banom",
    }
    return render(request, "dashboard/lembaga/form_berita_lembaga.html", content)


def data_banom_lembaga(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    countBerita = BeritaBanom.objects.count()
    berita_lembaga = BeritaBanom.objects.order_by("-tanggal")
    pagination = Paginator(berita_lembaga, 30)
    page_number = request.GET.get("page")
    page_obj = pagination.get_page(page_number)
    content = {
        "countBerita": countBerita,
        "page_obj": page_obj,
        "urldata": "dashboard / lembaga / data-berita-banom /",
        "info": "banom",
    }
    return render(request, "dashboard/lembaga/data-berita-lembaga.html", content)


def beritaBanomAll(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    newBerita = BeritaBanom.objects.latest("tanggal")
    kategori_berita = Banom.objects.all()

    berita = BeritaBanom.objects.exclude(id=newBerita.id).order_by("-tanggal")
    paginator = Paginator(berita, 30)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    content = {
        "newBerita": newBerita,
        "kategori_berita": kategori_berita,
        "page_obj": page_obj,
    }
    return render(request, "dashboard/lembaga/berita-lembaga.html", content)


def detailBeritaBanom(request):
    id_berita = int(request.GET.get("idBerita"))
    try:
        berita = BeritaBanom.objects.get(id=id_berita)
        berita_lain = BeritaBanom.objects.order_by("-tanggal")[:5]
        lembaga_lain = Banom.objects.all()
    except BeritaBanom.DoesNotExist:
        pass
    content = {
        "berita": berita,
        "beritaLain": berita_lain,
        "kategoriLain": lembaga_lain,
        "info": "banom",
    }
    return render(request, "dashboard/lembaga/detail-berita-lembaga.html", content)


def detailBanom(request):
    kategori_lembaga = request.GET.get("ktg")
    last_berita = None
    try:
        kategori_obj = Banom.objects.get(nama_lembaga=kategori_lembaga)
    except Banom.DoesNotExist:
        kategori_obj = None

    if kategori_obj:
        berita_lembaga = BeritaBanom.objects.filter(kategori=kategori_obj).order_by(
            "-tanggal"
        )[:4]

        if berita_lembaga:
            last_berita = berita_lembaga[0]
    else:
        berita_lembaga = None

    content = {
        "nama_lembaga": kategori_lembaga,
        "berita_lembaga": berita_lembaga,
        "nama": kategori_lembaga,
        "berita": berita_lembaga,
        "last_berita": last_berita,
        "kategori_obj": kategori_obj,
        "info": "banom",
    }

    return render(request, "dashboard/lembaga/detail-lembaga.html", content)


# Banom
def namaKategoriBanom(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")
    form = FormBanom()

    if request.method == "POST":
        form = FormBanom(request.POST)
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True, "message": "Berhasil disimpan."})
        else:
            for err in list(form.errors.values()):
                return JsonResponse({"success": False, "message": err})

    content = {
        "form": form,
        "title": "Form Banom",
        "urlForm": "/form/nama/banom/",
        "status_id": "form-lembaga",
        "urldata": "dashboard / lembaga / form-nama-banom /",
    }
    return render(request, "dashboard/lembaga/form-lembaga.html", content)


# berita Banom
@csrf_exempt  # hanya jika kamu mengirim via fetch tanpa CSRF (tapi sebaiknya tetap kirim token di header)
def beritaBanom(request):
    if request.method == "POST":
        form = FormBeritaBanom(request.POST, request.FILES)

        # Ambil aksi tombol yang ditekan: 'simpan' atau 'publish'
        aksi = request.POST.get("aksi")

        if form.is_valid():
            berita = form.save(commit=False)
            berita.user = request.user

            # Set status berdasarkan tombol
            if aksi == "publish":
                berita.status = True
            else:
                berita.status = False

            berita.save()

            return JsonResponse(
                {
                    "success": True,
                    "message": f"Berita berhasil {'dipublish' if aksi == 'publish' else 'disimpan'}.",
                }
            )
        else:
            return JsonResponse({"success": False, "messages": form.errors})

    # GET request (tampilkan form)
    form = FormBeritaBanom()
    content = {
        "form": form,
        "title": "Form Berita Banom",
        "urldata": "dashboard / Lembaga / Form Berita Banom",
        "urlForm": "/form/berita/banom/",
        "status_id": "form-berita-banom",
        "statusForm": "form-Banom",
    }
    return render(request, "dashboard/lembaga/form_berita_lembaga.html", content)


def editBeritaLembaga(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    # --- Ambil ID dari GET atau SESSION ---
    idBeritaLembaga = request.GET.get("id") or request.session.get("idberita")

    if idBeritaLembaga is None:
        return JsonResponse(
            {"success": False, "message": "ID berita tidak ditemukan."}, status=400
        )

    try:
        idBeritaLembaga = int(idBeritaLembaga)
    except ValueError:
        return JsonResponse(
            {"success": False, "message": "ID berita tidak valid."}, status=400
        )

    # Simpan ID ke session agar POST bisa tetap pakai
    request.session["idberita"] = idBeritaLembaga

    # --- Ambil data berita ---
    try:
        berita = BeritaLembaga.objects.get(id=idBeritaLembaga)
    except BeritaLembaga.DoesNotExist:
        return JsonResponse(
            {"success": False, "message": "Data berita tidak ditemukan."}, status=404
        )

    # --- Buat form sesuai method ---
    if request.method == "POST":
        form = FormBeritaLembaga(request.POST, request.FILES, instance=berita)
        if form.is_valid():
            form_save = form.save(commit=False)
            form_save.user = request.user
            form_save.save()
            return JsonResponse(
                {"success": True, "message": "Berita berhasil diperbarui."}
            )
        else:
            # Ambil error pertama untuk ditampilkan
            err_msg = list(form.errors.values())[0][0]
            return JsonResponse({"success": False, "message": err_msg})
    else:
        form = FormBeritaLembaga(instance=berita)

    # --- Render halaman edit ---
    content = {
        "status_id": "form-berita",
        "form": form,
        "statusForm": "update",
        "urlForm": "/edit/data/berita/lembaga/",
        "title": "Form Berita Lembaga",
        "urldata": "dashboard / Lembaga / Form Berita Lembaga",
    }
    return render(request, "dashboard/lembaga/form_berita_lembaga.html", content)


def hapusBeritaLembaga(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    if request.method == "POST":
        id_jason = json.loads(request.body)
        id = int(id_jason["id"])
        try:
            berita = BeritaLembaga.objects.get(id=id)
            berita.delete()
            return JsonResponse(
                {"success": True, "messages": "Berita berhasil dihapus."}
            )
        except BeritaLembaga.DoesNotExist:
            return JsonResponse(
                {"success": False, "messages": "Berita tidak di temukan."}
            )


# data berita lembaga
def data_berita_lembaga(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    countBerita = BeritaLembaga.objects.count()
    berita_lembaga = BeritaLembaga.objects.order_by("-tanggal")
    pagination = Paginator(berita_lembaga, 30)
    page_number = request.GET.get("page")
    page_obj = pagination.get_page(page_number)
    content = {
        "countBerita": countBerita,
        "page_obj": page_obj,
        "urldata": "dashboard / lembaga / data-berita-lembaga /",
        "info": "lembaga",
    }
    return render(request, "dashboard/lembaga/data-berita-lembaga.html", content)


def beritaLembagaAll(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")
    newBerita = BeritaLembaga.objects.latest("tanggal")
    kategori_berita = Lembaga.objects.all()

    berita = BeritaLembaga.objects.exclude(id=newBerita.id).order_by("-tanggal")
    paginator = Paginator(berita, 30)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    content = {
        "newBerita": newBerita,
        "kategori_berita": kategori_berita,
        "page_obj": page_obj,
    }
    return render(request, "dashboard/lembaga/berita-lembaga.html", content)


def detailBeritaLembaga(request):
    id_berita = int(request.GET.get("idBerita"))
    try:
        berita = BeritaLembaga.objects.get(id=id_berita)
        berita_lain = BeritaLembaga.objects.order_by("-tanggal")[:5]
        lembaga_lain = Lembaga.objects.all()
    except BeritaLembaga.DoesNotExist:
        pass
    content = {
        "berita": berita,
        "beritaLain": berita_lain,
        "kategoriLain": lembaga_lain,
        "info": "lembaga",
    }
    return render(request, "dashboard/lembaga/detail-berita-lembaga.html", content)


def detailLembaga(request):
    kategori_lembaga = request.GET.get("ktg")
    last_berita = None
    try:
        kategori_obj = Lembaga.objects.get(nama_lembaga=kategori_lembaga)
    except Lembaga.DoesNotExist:
        kategori_obj = None

    if kategori_obj:
        berita_lembaga = BeritaLembaga.objects.filter(kategori=kategori_obj).order_by(
            "-tanggal"
        )[:4]

        if berita_lembaga:
            last_berita = berita_lembaga[0]
    else:
        berita_lembaga = None

    content = {
        "nama_lembaga": kategori_lembaga,
        "berita_lembaga": berita_lembaga,
        "nama": kategori_lembaga,
        "berita": berita_lembaga,
        "last_berita": last_berita,
        "kategori_obj": kategori_obj,
        "info": "lembaga",
    }

    return render(request, "dashboard/lembaga/detail-lembaga.html", content)


def namaKategoriLembaga(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")
    form = FormLembaga()

    if request.method == "POST":
        form = FormLembaga(request.POST)
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True, "message": "Berhasil disimpan."})
        else:
            for err in list(form.errors.values()):
                return JsonResponse({"success": False, "message": err})

    content = {
        "form": form,
        "title": "Form Lembaga",
        "urlForm": "/form/kategori-lembaga/",
        "status_id": "form-lembaga",
        "urldata": "dashboard / lembaga / form-nama-lembaga /",
    }
    return render(request, "dashboard/lembaga/form-lembaga.html", content)


# berita lembaga
@csrf_exempt  # hanya jika kamu mengirim via fetch tanpa CSRF (tapi sebaiknya tetap kirim token di header)
def berita_lembaga(request):
    if request.method == "POST":
        form = FormBeritaLembaga(request.POST, request.FILES)

        # Ambil aksi tombol yang ditekan: 'simpan' atau 'publish'
        aksi = request.POST.get("aksi")

        if form.is_valid():
            berita = form.save(commit=False)
            berita.user = request.user

            # Set status berdasarkan tombol
            if aksi == "publish":
                berita.status = True
            else:
                berita.status = False

            berita.save()

            return JsonResponse(
                {
                    "success": True,
                    "message": f"Berita berhasil {'dipublish' if aksi == 'publish' else 'disimpan'}.",
                }
            )
        else:
            return JsonResponse({"success": False, "messages": form.errors})

    # GET request (tampilkan form)
    form = FormBeritaLembaga()
    content = {
        "form": form,
        "title": "Form Berita Lembaga",
        "urldata": "dashboard / Lembaga / Form Berita Lembaga",
        "urlForm": "/form/berita-lembaga/",
        "status_id": "form-berita-lembaga",
        "statusForm": "form-lembaga",
    }
    return render(request, "dashboard/lembaga/form_berita_lembaga.html", content)


# header atas navbar
def headerAtas(request):
    try:
        data = HeaderAtas.objects.latest("tanggal")
    except HeaderAtas.DoesNotExist:
        data = None

    if request.method == "POST":
        if data:
            form = HeaderAtasForm(request.POST, request.FILES, instance=data)
        else:
            form = HeaderAtasForm(request.POST, request.FILES)

        if form.is_valid():
            instance = form.save(commit=False)

            # Pertahankan gambar lama jika tidak ada upload baru
            if data:
                for field in ["img1", "img2", "img3"]:
                    if not request.FILES.get(field):
                        setattr(instance, field, getattr(data, field))

            instance.save()
            return JsonResponse({"success": True, "message": "Berhasil disimpan"})
        else:
            error_msg = list(form.errors.values())[0][0]
            return JsonResponse({"success": False, "message": error_msg})

    else:
        form = HeaderAtasForm(instance=data)

    content = {"form": form, "urldata": "Dashboard / header atas /"}
    return render(request, "dashboard/form_header_atas.html", content)


# sejarah / tentang website
def Sejarah(request):
    if request.user.is_authenticated:
        form = TentangKamiForm()
        try:
            data_sejarah = TentangWebsite.objects.latest("tanggal")
        except TentangWebsite.DoesNotExist:
            data_sejarah = None

        if data_sejarah:
            form = TentangKamiForm(instance=data_sejarah)
            if request.method == "POST":
                form = TentangKamiForm(
                    request.POST, request.FILES, instance=data_sejarah
                )
                if form.is_valid():
                    form.save()
                    return JsonResponse(
                        {"success": True, "message": "Perubahan berhasil di simpan"}
                    )
                else:
                    for i in list(form.errors.values()):
                        return JsonResponse({"success": False, "message": i})
        else:
            form = TentangKamiForm()
            if request.method == "POST":
                print(request.POST)
                form = TentangKamiForm(request.POST, request.FILES)
                if form.is_valid():
                    form.save()
                    return JsonResponse(
                        {"success": True, "message": "Berhasil di simpan"}
                    )
                else:
                    for i in list(form.errors.get_json_data().values()):
                        return JsonResponse({"success": False, "message": i})

    context = {"form": form}
    return render(request, "website/sejarah.html", context)


# form kontak
def formKontak(request):
    if request.user.is_authenticated:
        try:
            data_kontak = Kontak.objects.latest("tanggal")
        except Kontak.DoesNotExist:
            data_kontak = None

        if data_kontak:
            form = KontakForm(instance=data_kontak)
            if request.method == "POST":
                form = KontakForm(request.POST, instance=data_kontak)
                if form.is_valid():
                    form_save = form.save(commit=False)
                    form_save.user = request.user
                    form_save.save()
                    return JsonResponse(
                        {"success": True, "message": "Kontak berhasil di simpan"}
                    )
                else:
                    return JsonResponse({"success": False, "message": form.errors})
        else:
            form = KontakForm()
            if request.method == "POST":
                form = KontakForm(request.POST)
                if form.is_valid():
                    form_save = form.save(commit=False)
                    form_save.user = request.user
                    form_save.save()
                    return JsonResponse(
                        {"success": True, "message": "Kontak berhasil di simpan"}
                    )
                else:
                    return JsonResponse({"success": False, "message": form.errors})

        context = {
            "form": form,
            "urldata": "dashboard / form kontak/",
        }
        return render(request, "dashboard/form_kontak.html", context)
    else:
        messages.error(request, "Anda bukan admin!")
        return redirect("/")


# pesan
@require_POST  # Pastikan view ini hanya menerima permintaan POST
def pesanView(request):
    # 2. Pemrosesan POST
    # request.method == "POST" sudah dijamin oleh @require_POST
    form = PesanForm(request.POST)

    if form.is_valid():
        # LAKUKAN OPERASI TAMBAHAN SEBELUM SAVE (Misalnya, mengisi field user)
        # pesan = form.save(commit=False)
        # pesan.user = request.user
        # pesan.save()

        form.save()  # Simpan form
        return JsonResponse(
            {"success": True, "message": "Pesan berhasil dikirim"}, status=201
        )
        # Status 201: Created, lebih spesifik untuk pembuatan data baru
    else:
        # 3. Penanganan Error Validasi yang Lebih Baik (Mengembalikan semua error)
        error_messages = {}
        # Gunakan form.errors.items() untuk mendapatkan nama field dan pesannya
        for field, errors in form.errors.items():
            # Mengambil hanya pesan error pertama per field
            error_messages[field] = errors[0]

        return JsonResponse(
            {
                "success": False,
                "message": "Validasi gagal. Mohon periksa input Anda.",
                "errors": error_messages,  # Kirim objek error lengkap untuk client-side
            },
            status=400,
        )  # Status 400: Bad Request


# halaman kontak
def KontakKami(request):
    form = PesanForm()
    context = {"form": form}
    return render(request, "website/kontak_kami.html", context)


def TentangWwebsite(request):
    try:
        data_tentang_website = TentangWebsite.objects.latest("-tanggal")
    except TentangWebsite.DoesNotExist as e:
        data_tentang_website = None
        pass
    form = TentangKamiForm()
    sejarah = TentangWebsite.objects.last()
    if request.method == "POST":
        form = TentangKamiForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()

    context = {"sejarah": data_tentang_website, "form": form, "sejarah": sejarah}
    return render(request, "website/tentang_website.html", context)


def LogoutUser(request):
    try:
        logout(request)
        return JsonResponse({"success": True, "message": "Logout berhasil"})
    except Exception as e:
        return JsonResponse({"success": False, "message": e})


# login user
def LoginUser(request):
    if request.user.is_authenticated:
        return redirect("/")
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        dataUserAll = User.objects.all()
        if dataUserAll.filter(username=username).exists():
            dataUser = User.objects.get(username=username)
            if check_password(password, dataUser.password):
                user = authenticate(request, username=username, password=password)
                if user is not None:
                    login(request, user)
                    return JsonResponse({"success": True, "message": "Login berhasil"})
                else:
                    return JsonResponse(
                        {"success": False, "message": "Username salah."}
                    )
            else:
                return JsonResponse({"success": False, "message": "Password salah."})
        else:
            return JsonResponse(
                {"success": False, "message": "Username belum terdaftar."}
            )
    context = {"urldata": "dashboard / Login"}
    return render(request, "website/login.html", context)


# register akun user
def RegisterUser(request):
    form = RegisterForm()
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form_save = form.save(commit=False)
            form_save.is_active = True
            form_save.is_staff = True
            form_save.save()
            user = authenticate(
                request,
                username=request.POST["username"],
                password=request.POST["password1"],
            )
            login(request, user)
            return JsonResponse(
                {"success": True, "message": "Akun berhasil didaftarkan."}
            )
        else:
            for i in list(form.errors.values()):
                return JsonResponse({"success": True, "message": i})

    context = {
        "form": form,
    }
    return render(request, "website/regiter.html", context)


# register edit akun dashboard
def ProfileViews(request):
    if request.user.is_authenticated:
        dataProfile = ProfileUser.objects.get(user__id=request.user.id)
        form = ProfileForm(instance=dataProfile)
        if request.method == "POST":
            form = ProfileForm(request.POST, request.FILES, instance=dataProfile)
            if form.is_valid():
                form_save = form.save(commit=False)
                form_save.user = request.user
                form_save.save()
                return JsonResponse(
                    {"success": True, "message": "Profile berhasil di simpan"}
                )
            else:
                for i in list(form.errors.values()):
                    return JsonResponse(
                        {"success": False, "message": "Profile gagal di simpan"}
                    )
        context = {
            "form": form,
            "profile": dataProfile,
            "urldata": "dashboard / Profile",
            "activeProfile": True,
        }
        return render(request, "dashboard/profile.html", context)
    else:
        messages.error(request, "Anda bukan admin!")
        return redirect("website:beranda")


# edit header bg website
def EditBgHeader(request):
    if request.user.is_authenticated:
        try:
            data_header = EditHeader.objects.filter(status=True).latest("tanggal")
        except EditHeader.DoesNotExist:
            data_header = None

        if data_header:
            form = EditBgHeaderForm(instance=data_header)
            if request.method == "POST":
                form = EditBgHeaderForm(
                    request.POST, request.FILES, instance=data_header
                )
                if form.is_valid():
                    form_save = form.save(commit=False)
                    form_save.status = True
                    form_save.save()
                    return JsonResponse(
                        {"success": True, "message": "Perubahan berhasil di simpan"}
                    )
                else:
                    for err in list(form.errors.values()):
                        return JsonResponse({"success": True, "message": err})
        else:
            form = EditBgHeaderForm()
            if request.method == "POST":
                form = EditBgHeaderForm(request.POST, request.FILES)
                if form.is_valid():
                    form_save = EditHeader(
                        gambar=request.FILES["gambar"],
                        judulHeader=request.POST["judulHeader"],
                        namaFooter=request.POST["namaFooter"],
                        deskripsiHeader=request.POST["deskripsiHeader"],
                        status=True,
                    )
                    form_save.save()
                    return JsonResponse(
                        {"success": True, "message": "Perubahan berhasil di simpan"}
                    )
                else:
                    for i in list(form.errors.values()):
                        return JsonResponse({"success": True, "message": err})

        context = {"form": form, "urldata": "dashboard / Edit Header"}
        return render(request, "dashboard/edit_header.html", context)
    else:
        messages.error(request, "Anda bukan admin!")
        return redirect("website:beranda")


# edit logo
def EditLogo(request):
    if request.user.is_authenticated:
        try:
            data_logo = EditHeader.objects.filter(status=False).latest("tanggal")
        except EditHeader.DoesNotExist:
            data_logo = None

        if data_logo:
            form = EditLogoForm(instance=data_logo)
            if request.method == "POST":
                form = EditLogoForm(request.POST, request.FILES, instance=data_logo)
                if form.is_valid():
                    form.save()
                    return JsonResponse(
                        {"success": True, "message": "Perubahan berhasil di simpan"}
                    )
                else:
                    for err in list(form.errors.values()):
                        return JsonResponse({"success": False, "message": err})
        else:
            form = EditLogoForm()
            if request.method == "POST":
                form = EditLogoForm(request.POST, request.FILES)
                if form.is_valid():
                    form_save = EditHeader(
                        logo=request.FILES["logo"],
                        namaFooter=request.POST["namaFooter"],  
                    )
                    form_save.save()
                    return JsonResponse(
                        {"success": True, "message": "Perubahan berhasil di simpan"}
                    )
                else:
                    for error in list(form.errors.values()):
                        return JsonResponse({"success": False, "message": error})

        context = {"form": form, "urldata": "dashboard / edit logo"}
        return render(request, "dashboard/edit_logo.html", context)
    else:
        messages.error(request, "Anda bukan admin!")
        return redirect("website:beranda")


# search user / cari user
def SearhUser(request):
    if request.method == "POST":
        searchJson = json.loads(request.body)
        try:
            search = searchJson.get("keyword")
            user = User.objects.filter(
                Q(username__icontains=search)
                | Q(first_name__icontains=search)
                | Q(last_name__icontains=search)
                | Q(email__icontains=search)
            )

            render_form = render_to_string(
                "dashboard/search_user.html", {"page_obj": user}, request=request
            )
            formJson = {"success": True, "user": render_form}
            return JsonResponse(formJson)

        except User.DoesNotExist:
            formJson = {"success": False, "user": "data tidak ditemukan"}
            return JsonResponse(formJson)


# edit user
def EditUserViews(request, id):
    idJson = int(id)
    data_user = User.objects.get(id=idJson)
    formEditUser = UpdateUserForm(instance=data_user)
    render_form = render_to_string(
        "dashboard/edit_berita.html", {"form": formEditUser}, request=request
    )
    try:
        if request.method == "POST":
            form = UpdateUserForm(request.POST, instance=data_user)
            if form.is_valid():
                form.save()
                return JsonResponse(
                    {"success": True, "message": "Perubahan berhasil di simpan"}
                )
            else:
                error = form.errors.get_json_data()
                return JsonResponse(
                    {
                        "success": False,
                        "message": f"Perubahan gagal di simpan \n {error}",
                    }
                )
        else:
            formJson = {"success": True, "formEdit": render_form}
            return JsonResponse(formJson)
    except User.DoesNotExist:
        formJson = {"success": False, "formEdit": "data tidak ditemukan"}
        return JsonResponse(formJson)


# edit password
def EditPassword(request):
    form = EditPasswordForm(request.user)
    if request.method == "POST":
        form = EditPasswordForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Password berhasil di edit.")
            return redirect("website:edit-user")
        else:
            for i in list(form.errors.values()):
                messages.error(request, f"Terjadi kesalahan:\n{i}")
            return redirect("website:edit-password-user")
    return render(
        request,
        "dashboard/edit_password.html",
        {"form": form, "urldata": "dashboard / edit password"},
    )


# edituser
def EditUser(request):
    user = User.objects.get(id=request.user.id)
    form = UpdateUserForm(instance=user)
    if request.method == "POST":
        form = UpdateUserForm(request.POST, instance=user)
        if form.is_valid():
            form.save()

            messages.success(request, "User berhasil di edit.")
            return redirect("website:edit-user")
        else:
            for i in list(form.errors.values()):
                messages.error(request, f"Terjadi kesalahan:\n{i}")
            return redirect("website:edit-user")

    context = {"form": form, "urldata": "dashboard / Edit User"}
    return render(request, "dashboard/edit_user.html", context)


# user di adikan admin
def AddUserAdmin(request, id):
    try:
        idData = int(id)
        user = User.objects.get(id=idData)
        if user.is_superuser == False:
            user.is_superuser = True
            user.is_staff = True
            user.save()
            return JsonResponse(
                {"success": True, "messages": "User berhasil di jadikan admin."}
            )
        else:
            user.is_superuser = False
            user.save()
            return JsonResponse(
                {"success": True, "messages": "User berhasil di jadikan staff."}
            )
    except User.DoesNotExist:
        return JsonResponse({"success": False, "messages": "User tidak di temukan."})
    except Exception as e:
        return JsonResponse({"success": False, "messages": f"Terjadi kesalahan \n {e}"})


# hapus data user
def HapusUser(request, id):
    try:
        idData = int(id)
        user = User.objects.get(id=idData)
        user.delete()
        return JsonResponse({"success": True, "messages": "User berhasil di hapus."})
    except User.DoesNotExist:
        return JsonResponse({"success": False, "messages": "User tidak di temukan."})
    except Exception as e:
        return JsonResponse({"success": False, "messages": "Terjadi kesalahan."})


# data user all
def DataUserAll(request):
    if request.user.is_authenticated:
        dataUser = User.objects.all()
        countUser = User.objects.count()
        paginator = Paginator(dataUser, 30)
        page_namber = request.GET.get("page")
        page_obj = paginator.get_page(page_namber)
        context = {
            "dataUser": dataUser,
            "page_obj": page_obj,
            "countUser": countUser,
            "urldata": "dashboard / data-user-all /",
        }
        return render(request, "dashboard/data_user.html", context)
    else:
        messages.error(request, "Anda bukan admin!")
        return redirect("website:beranda")






def get_anggota_berurutan(parent=None):
    hasil = []
    jabatans = Jabatan.objects.filter(parent=parent).order_by('id')

    for jabatan in jabatans:
        # tambahkan semua anggota dari jabatan ini
        anggota_set = jabatan.anggota.all()
        for anggota in anggota_set:
            hasil.append(anggota)
        # tambahkan anggota dari bawahan jabatan ini
        hasil += get_anggota_berurutan(parent=jabatan)
    return hasil

# halaman beranda website
def Beranda(request):
    try:
        data_galery = Galery.objects.all().order_by("-tanggal")[:6]
    except Galery.DoesNotExist:
        data_galery = None
    berita = None
    try:
        berita = Berita.objects.order_by("-tanggal").filter(status=True)[:7]
        last_berita = berita[0] if berita.exists() else None
        if last_berita:
            berita_terkini = Berita.objects.exclude(id=last_berita.id).order_by("-tanggal")[
            :7
        ]
        else:
            berita_terkini = None
        berita_terpopuler = Berita.objects.order_by("-view")[:5]
    except Berita.DoesNotExist:
        last_berita = None
        berita_terkini = None
        berita_terpopuler = None

    try:
        header_baru = EditHeader.objects.filter(status=True).latest("tanggal")
    except Exception:
        header_baru = None

    try:
        img_header = HeaderAtas.objects.latest("tanggal")
    except HeaderAtas.DoesNotExist:
        img_header = None

    data = (
        VisitorLog.objects.values("city")
        .annotate(jumlah=Count("id"))
        .order_by("-jumlah")
    )
    
    try:
        kajian = Kajian.objects.last()
        kajian_lain = None
        if kajian:
            kajian_lain = Kajian.objects.order_by("-tanggal").exclude(id=kajian.id)[:4]
        else:
            kajian_lain = None
    except Kajian.DoesNotExist:
        kajian = None
        kajian_lain = None
    
    try:
        anggotaBerurutan = get_anggota_berurutan()
        print(anggotaBerurutan)
    except Exception:
        anggotaBerurutan = None
    

    # Pisahkan nama kota dan jumlah ke dalam 2 list
    kota = [item["city"] or "Tidak diketahui" for item in data]
    jumlah = [item["jumlah"] for item in data]
    total_pengunjung = sum(jumlah)

    context = {
        "header": header_baru,
        "galery": data_galery,
        "berita": berita_terkini,
        "kota": json.dumps(kota),
        "jumlah": json.dumps(jumlah),
        "totalPengunjung": total_pengunjung,
        "beranda": True,
        "last_berita": last_berita,
        "berita_terpopuler": berita_terpopuler,
        "imgHeader": img_header,
        "kajian": kajian,
        "kajianLain":kajian_lain,
        "anggotaBerurutan":anggotaBerurutan
    }
    return render(request, "website/beranda.html", context)

from struktur.models import *
# dashboard admin
def dashboardAdmin(request):
    
    acak = random.randint(1, 10000)
    if request.user.is_authenticated:

        try:
            jumlah_user = User.objects.count()
            dataUser = User.objects.all()
        except User.DoesNotExist:
            jumlah_user = 0
            dataUser = None

        try:
            jumlah_berita = Berita.objects.count()
            jumlah_tulisan = Berita.objects.filter(user=request.user).count()
        except Berita.DoesNotExist:
            jumlah_berita = 0
            jumlah_tulisan = 0
        try:
            programCount = ProgramKerja.objects.count()
        except ProgramKerja.DoesNotExist:
            programCount = 0
            
        try:
            pesanCount = Pesan.objects.count()
        except Pesan.DoesNotExist:
            pesanCount = 0
            
        try:
            konsultasiCount = Konsultasi.objects.count()
        except Konsultasi.DoesNotExist:
            konsultasiCount = 0
            
        try:
            lembagaCount = BeritaLembaga.objects.count()
        except BeritaLembaga.DoesNotExist:
            lembagaCount = 0
        
        try:
            rantingCount = BeritaRanting.objects.count()
        except BeritaRanting.DoesNotExist:
            rantingCount = 0
        
        try:
            banomCount = BeritaBanom.objects.count()
        except BeritaBanom.DoesNotExist:
            banomCount = 0
            
        if request.user.is_authenticated:
            context = {
                "dataUser": dataUser,
                "urldata": "dashboard /",
                "jumlah_user": jumlah_user,
                "jumlah_berita": jumlah_berita,
                "jumlah_tulisan": jumlah_tulisan,
                "programCount":programCount,
                "pesanCount":pesanCount,
                "konsultasiCount":konsultasiCount,
                "lembagaCount":lembagaCount,
                "rantingCount":rantingCount,
                "banomCount":banomCount,
                "acak": acak,
                "dashboard": True,
            }
            return render(request, "dashboard/index_user.html", context)
        else:
            messages.error(request, "Anda belum login")
            return redirect("website:beranda")
    else:
        messages.error(request, "Anda bukan admin!")
        return redirect("website:beranda")
