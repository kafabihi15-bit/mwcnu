from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate
from django.http import JsonResponse
import json
from django.template.loader import render_to_string
from django.core.paginator import Paginator
from django.db.models import Q
from collections import OrderedDict
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt


# Create your views here.
from berita.forms import *
from berita.models import *
import os

def DetailKajian(request):
    idData = request.GET.get("detail").strip("}")
    id = int(idData)
    BeritaDetail = Kajian.objects.get(id=id)
    diTonton = BeritaDetail.view + 1
    BeritaDetail.view = diTonton
    BeritaDetail.save()

    berita_lain = (
        Kajian.objects.exclude(id=id)
        .order_by("-tanggal")
        .filter(lokasi=BeritaDetail.lokasi)
    )

    kategori_lain = Kajian.objects.exclude(lokasi=BeritaDetail.lokasi).order_by(
        "-tanggal"
    )
    kategoriLianDict = OrderedDict()

    for i in kategori_lain:
        if i.lokasi not in kategoriLianDict:
            kategoriLianDict[i.lokasi] = i

    context = {
        "urldata": "dashboard / berita / detail-berita /",
        "berita": BeritaDetail,
        "beritaLain": berita_lain,
        "kategoriLain": kategoriLianDict,
    }
    return render(request, "dashboard/kajian/detail-kajian.html", context)


# menyajikan kajian
def kajianViews(request):
    try:
        new_berita = Kajian.objects.last()
        berita = None
        page_obj = None
        kategori_berita = None
        if new_berita:
            berita = Kajian.objects.exclude(id=new_berita.id).order_by("-tanggal")
            if berita:
                berita = Kajian.objects.exclude(id=new_berita.id).order_by("-tanggal")
            else:
                berita=None
            paginator = Paginator(berita, 30)
            page_number = request.GET.get("page")
            if paginator:
                page_obj = paginator.get_page(page_number)
            else:
                page_obj = None
            kategori_berita = Kajian.objects.values_list("lokasi", flat=True).distinct()
            if kategori_berita:
                kategori_berita = Kajian.objects.values_list("lokasi", flat=True).distinct()
            else:
                kategori_berita = None
        else:
            berita = None
            kategori_berita = None
    except Berita.DoesNotExist:
        new_berita = None
        page_obj = None
        pass
    
    context = {
        "newBerita": new_berita,
        "page_obj": page_obj,
        "activeBerita": True,
        "kategori_berita": kategori_berita,
    }
    return render(request, "dashboard/kajian/kajian.html", context)

# hapus kajian
def hapusKajian(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    if request.method == "POST":
        id_jason = json.loads(request.body)
        id = int(id_jason["id"])
        try:
            berita = Kajian.objects.get(id=id)
            berita.delete()
            return JsonResponse(
                {"success": True, "messages": "Berita berhasil dihapus."}
            )
        except Kajian.DoesNotExist:
            return JsonResponse(
                {"success": False, "messages": "Berita tidak di temukan."}
            )


# edit kajian
def editKajian(request):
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
        berita = Kajian.objects.get(id=idBeritaLembaga)
    except Kajian.DoesNotExist:
        return JsonResponse(
            {"success": False, "message": "Data berita tidak ditemukan."}, status=404
        )

    # --- Buat form sesuai method ---
    if request.method == "POST":
        form = KajianForm(request.POST, request.FILES, instance=berita)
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
        form = KajianForm(instance=berita)

    # --- Render halaman edit ---
    content = {
        "status_id": "form-berita",
        "form": form,
        "statusForm": "update",
        "urlForm": "/berita/edit/kajian/user/",
        "title": "Form Update Kajian",
        "urldata": "dashboard / Lembaga / Form Update Kajian",
    }
    return render(request, "dashboard/kajian/form_kajian.html", content)


# data kajian
def dataKajian(request):
    if not request.user.is_authenticated:
        messages.error(request, "Anda belum login.")
        return redirect("website:beranda")

    countBerita = Kajian.objects.count()
    berita_lembaga = Kajian.objects.order_by("-tanggal")
    pagination = Paginator(berita_lembaga, 30)
    page_number = request.GET.get("page")
    page_obj = pagination.get_page(page_number)
    content = {
        "countBerita": countBerita,
        "page_obj": page_obj,
        "urldata": "dashboard / lembaga / data-berita-ranting /",
        "info": "kajian",
    }
    return render(request, "dashboard/kajian/data-kajian.html", content)


# kajian
@csrf_exempt  # hanya jika kamu mengirim via fetch tanpa CSRF (tapi sebaiknya tetap kirim token di header)
def formKajian(request):
    if request.method == "POST":
        form = KajianForm(request.POST, request.FILES)

        if form.is_valid():
            berita = form.save(commit=False)
            berita.user = request.user
            berita.save()

            return JsonResponse(
                {
                    "success": True,
                    "message": f"Berita berhasil disimpan.",
                }
            )
        else:
            return JsonResponse({"success": False, "messages": form.errors})

    # GET request (tampilkan form)
    form = KajianForm()
    content = {
        "form": form,
        "title": "Form Kajian",
        "urldata": "dashboard / Lembaga / Form Kajian",
        "urlForm": "/berita/kajian-form/",
        "status_id": "form-berita-kajian",
        "statusForm": "form-kajian",
    }
    return render(request, "dashboard/kajian/form_kajian.html", content)


# Detail berita
def DetailBerita(request):
    idData = int(request.GET.get("detail"))
    BeritaDetail = Berita.objects.get(id=idData)
    diTonton = BeritaDetail.view + 1
    BeritaDetail.view = diTonton
    BeritaDetail.save()

    berita_lain = (
        Berita.objects.exclude(id=idData)
        .order_by("-tanggal")
        .filter(kategori=BeritaDetail.kategori)
    )

    kategori_lain = Berita.objects.exclude(kategori=BeritaDetail.kategori).order_by(
        "-tanggal"
    )
    kategoriLianDict = OrderedDict()

    for i in kategori_lain:
        if i.kategori not in kategoriLianDict:
            kategoriLianDict[i.kategori] = i
    print(berita_lain)
    print(kategoriLianDict)
    context = {
        "urldata": "dashboard / berita / detail-berita /",
        "berita": BeritaDetail,
        "beritaLain": berita_lain,
        "kategoriLain": kategoriLianDict,
        "request": request,
    }
    return render(request, "website/detail_berita.html", context)

# cari tulisan user
def CariTulisanUser(request):
    tulisan_saya = None
    if request.method == "POST":
        try:
            cari = request.POST["cari"] or None
            tulisan = Berita.objects.filter(
                Q(judul__contains=cari) | Q(kategori__kategori__contains=cari)
            )
            tulisan_saya = tulisan.filter(user=request.user) or None
            if tulisan_saya is None:
                messages.error(request, "Tulisan tidak di temukan.")
                return redirect("berita:cari-tulisan")
        except Berita.DoesNotExist:
            messages.error(request, "Data tidak di temukan.")
            return redirect("berita:cari-tulisan")
        except Exception as e:
            messages.error(request, "Isi inputan cari tulisan dengan benar.")
            return redirect("berita:cari-tulisan")

    context = {"urldata": "dashboard / berita / cari-tulisan /", "tulisan": tulisan_saya}
    return render(request, "dashboard/cari_tulisan_user.html", context)


# cari berita /search
def cariBerita(request):
    berita = None
    if request.method == "POST":
        try:
            cari = request.POST["cari"] or None
            berita = (
                Berita.objects.filter(
                    Q(judul__contains=cari) | Q(kategori__kategori__contains=cari)
                )
                or None
            )
            if berita is None:
                messages.error(request, "Berita tidak di temukan.")
                return redirect("berita:cari-berita")
        except Berita.DoesNotExist:
            messages.error(request, "Data tidak di temukan.")
            return redirect("berita:cari-berita")
        except Exception as e:
            messages.error(request, "Isi inputan cari berita dengan benar.")
            return redirect("berita:cari-berita")
    context = {"urldata": "dashboard / berita / cari-berita /", "berita": berita}
    return render(request, "dashboard/cari_berita.html", context)


# edit galery
def editGalery(request):
    # Attempt to get the gallery ID from the request's GET parameters
    idGet = request.GET.get("id")

    if idGet:
        # If the ID is present, store it in the session and fetch the gallery item
        id = int(idGet)
        request.session["id"] = id
        galery = Galery.objects.get(id=id)
        galery_dict = galery.__dict__

        # Initialize the form with the gallery instance data
        form = GaleryForm(instance=galery)

        # Render the form into HTML
        html_form = render_to_string(
            "dashboard/form_edit_galery.html", {"form": form}, request=request
        )
    else:
        if request.method == "POST":
            # Retrieve the gallery ID from the session for POST requests
            json_id = request.session["id"]
            idGet = int(json_id)
            galery = Galery.objects.get(id=idGet)
            try:
                # Create a form instance with the provided data and files
                form = GaleryForm(
                    request.POST or None, request.FILES or None, instance=galery
                )
                # Validate and save the form if valid
                if form.is_valid():
                    form_save = form.save(commit=False)
                    form_save.user = request.user
                    form_save.save()
                    return JsonResponse(
                        {"success": True, "message": "Galery berhasil di update."}
                    )
                else:
                    messages.error(request, form.errors)
                    return JsonResponse(
                        {
                            "success": False,
                            "message": "Galery gagal di update \n" + str(form.errors),
                        }
                    )
            except Galery.DoesNotExist:
                print(form.errors)
                return JsonResponse(
                    {"success": False, "message": "Data galery tidak di temukan."}
                )
            except Exception as err:
                print(err)
                return JsonResponse(
                    {"success": False, "message": f"Terjadi kesalahan {err}"}
                )

    # Return a JsonResponse containing the rendered form HTML
    return JsonResponse(
        {"success": True, "htmlForm": html_form, "message": "form edit"}
    )


# cari galery
def cariGalery(request):
    galery = None
    if request.method == "POST":
        try:
            cari = request.POST["cari"] or None
            galery = (
                Galery.objects.filter(
                    Q(judul__contains=cari) | Q(lokasi__contains=cari)
                )
                or None
            )
            if galery is None:
                messages.error(request, "Galery tidak di temukan.")
                return redirect("berita:cari-galery")
        except Galery.DoesNotExist:
            messages.error(request, "Data tidak di temukan.")
            return redirect("berita:cari-galery")
        except Exception as e:
            messages.error(request, "Isi inputan cari galery dengan benar.")
            return redirect("berita:cari-galery")
    context = {"urldata": "dashboard / berita / cari-galery /", "galery": galery}
    return render(request, "dashboard/cari_galery.html", context)


# hapus galery
def hapusGalery(request):
    if request.method == "POST":
        json_id = json.loads(request.body)
        idGet = json_id.get("id")
        id = int(idGet)
        try:
            Galery.objects.get(id=id).delete()
            return JsonResponse(
                {"success": True, "message": "Berita berhasil dihapus."}
            )
        except Galery.DoesNotExist:
            return JsonResponse(
                {"success": False, "message": "Galery tidak ditemukan."}
            )
        except Exception as e:
            return JsonResponse({"success": False, "message": f"Terjadi kesalahan {e}"})
    else:
        return JsonResponse({"success": False, "message": "Terjadi kesalahan."})


# Tampilan Galery
def TampilanGalery(request):
    data_galery = Galery.objects.all()
    galery_terakhir = data_galery.last()
    jumlah_galery = Galery.objects.count()
    tanggal_aktif = galery_terakhir.tanggal.year if galery_terakhir else 2025
    paginator = Paginator(data_galery, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    context = {
        "page_obj": page_obj,
        "activeGalery": True,
        "tahun_aktif": tanggal_aktif,
        "jumlah_galery": jumlah_galery,
    }
    return render(request, "website/galery.html", context)

def semuaFotoGalery(request, id):
    data_galery = Galery.objects.get(id=id)
    context = {"galery": data_galery}
    return render(request, "website/semua_foto_galery.html", context)
# Data galery
def DataGalery(request):
    if request.user.is_authenticated:
        # Retrieve all gallery items for the logged-in user, ordered by date
        galery_all = Galery.objects.order_by("-tanggal")
        # Count the total number of gallery items
        countGalery = galery_all.count()
        # Paginate the gallery items with 20 items per page
        paginator = Paginator(galery_all, 20)
        page_number = request.GET.get("page")
        page_obj = paginator.get_page(page_number)
        # Context dictionary to pass to the template

        print(countGalery, "jumlah galery")
        context = {
            "page_obj": page_obj,
            "countGalery": countGalery,
            "urldata": "dashboard / berita / data-galery-all /",
        }
        # Render the template with the context
        return render(request, "dashboard/data_galery.html", context)
    else:
        messages.error(request, "Anda belum login.")
        return redirect("/")


# tambah Galery
def formGalery(request):
    if request.user.is_authenticated:
        form = GaleryForm()
        if request.method == "POST":
            form = GaleryForm(request.POST, request.FILES)
            if form.is_valid():
                form_save = form.save(commit=False)
                form_save.user = request.user
                form_save.save()
                return JsonResponse(
                    {"success": True, "message": "Foto kegiatan berhasil di simpan."}
                )
            else:
                for field, errors in form.errors.items():
                    for error in errors:
                        return JsonResponse(
                            {
                                "success": False,
                                "message": f"Galery gagal di simpan \n {error}",
                            }
                        )
        contex = {"urldata": "dashboard / galery /", "form": form,
                  "status_id":'form-galeri',
                  "title":"Form Foto Kegiatan",
                  "statusForm":"tambah",
                  }
                  
        return render(request, "website/galeryfrom.html", contex)
    else:
        messages.error(request, "Anda belum login.")
        return redirect("/")


def Unpublish(request):
    print("unpulish sansgahsvxywqexvwque cq")
    if request.user.is_authenticated:
        if request.method == "POST":
            idJson = json.loads(request.body)
            try:
                idData = int(idJson.get("id"))
                berita = Berita.objects.get(id=idData)
                berita.status = False
                berita.save()
                return JsonResponse(
                    {"success": True, "messages": "Data berhasil di publish"}
                )
            except Berita.DoesNotExist:
                return JsonResponse(
                    {"success": False, "messages": "Data gagal di publish"}
                )
    else:
        messages.error(request, "Anda belum login.")
        return redirect("berita:data-berita-all")


# publish berita
def PublishBerita(request):
    if request.user.is_authenticated:
        if request.method == "POST":
            idJson = json.loads(request.body)
            try:
                idData = int(idJson.get("id"))
                print(idData)
                berita = Berita.objects.get(id=idData)
                berita.status = True
                berita.save()
                print(berita.status)
                return JsonResponse(
                    {"success": True, "messages": "Data berhasil di simpan"}
                )
            except Berita.DoesNotExist:
                return JsonResponse(
                    {"success": False, "messages": "Data berhasil di simpan"}
                )
    else:
        messages.error(request, "Anda belum login.")
        return redirect("berita:data-berita-all")


# delete tulisan user
def HapusBeritaUser(request):
    if request.method == "POST":
        try:
            idJSON = json.loads(request.body)
            idData = int(idJSON.get("id"))
            beritaUser = Berita.objects.get(pk=idData)
            print(beritaUser)
            beritaUser.delete()
            messages.success(request, "Berita berhasil dihapus.")
            return JsonResponse({"success": True})
        except Berita.DoesNotExist:
            messages.error(request, "Data tidak di temukan.")
            return JsonResponse({"success": False})
        except Exception as e:
            messages.error(request, "Terjadi kesalahan.")
            return JsonResponse({"success": False})


from django.views.decorators.csrf import csrf_exempt


@csrf_exempt
def upload_gambar(request):
    if request.method == "POST" and request.FILES.get("upload"):
        upload = request.FILES["upload"]
        # Simpan file ke media/uploads/
        file_path = f"media/uploads/{upload.name}"
        with open(file_path, "wb+") as destination:
            for chunk in upload.chunks():
                destination.write(chunk)

        return JsonResponse(
            {
                "uploaded": 1,
                "fileName": upload.name,
                "url": f"/media/uploads/{upload.name}",
            }
        )
    return JsonResponse({"uploaded": 0})


# Hapus berita
def HapusBerita(request):
    if request.method == "POST":
        id = json.loads(request.body)
        idData = int(id.get("id"))
        try:
            berita = Berita.objects.get(id=idData)
            berita.delete()
            return JsonResponse(
                {"success": True, "messages": "Berita berhasil dihapus."}
            )
        except Berita.DoesNotExist as err:
            return JsonResponse(
                {"success": False, "messages": "Terjadi keslaahan {err}"}
            )
    return JsonResponse({"success": False, "messages": "Terjadi kesalahan."})


# Tulisan setiap user
def TulisanUser(request):
    userLogin = User.objects.get(username=request.user.username)
    semua_tulisanUser = Berita.objects.filter(user=userLogin).order_by("-tanggal")
    countTulisan = semua_tulisanUser.count()
    paginator = Paginator(semua_tulisanUser, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    form = BeritaForm()
    if request.method == "POST":
        form = BeritaForm(request.POST, request.FILES)
        if form.is_valid():
            form_save = form.save(commit=False)
            form_save.user = request.user
            form_save.save()
            messages.success(request, "Berita berhasil ditambahkan.")
            return redirect("berita:data-berita-user")
        else:
            messages.error(request, "Terjadi kesalahan!")
            return redirect("berita:data-berita-user")
    conetxt = {
        "page_obj": page_obj,
        "countTulisan": countTulisan,
        "urldata": "dashboard / berita / tulisan-user /",
        "form": form,
    }

    return render(request, "dashboard/tulisan_user.html", conetxt)


# view/ tampilan berita
def beritaViews(request):
    kategori_berita = None
    try:
        new_berita = Berita.objects.latest("tanggal")
        berita = (
            Berita.objects.exclude(id=new_berita.id)
            .order_by("-tanggal")
            .filter(status=True)
        )
        paginator = Paginator(berita, 30)
        page_number = request.GET.get("page")
        page_obj = paginator.get_page(page_number)
        kategori_berita = Kategori.objects.values_list("kategori", flat=True).distinct()
        if kategori_berita:
            kategori_berita = Kategori.objects.values_list("kategori", flat=True).distinct()
        else:
            kategori_berita = None
    except Berita.DoesNotExist:
        new_berita = None
        page_obj = None
        pass
    context = {
        "newBerita": new_berita,
        "page_obj": page_obj,
        "activeBerita": True,
        "kategori_berita": kategori_berita,
    }
    return render(request, "website/berita.html", context)


# data all berita
def DataBerita(request):
    form = BeritaForm()
    berita = Berita.objects.count()
    semua_berita = Berita.objects.all().order_by("-tanggal")
    paginator = Paginator(semua_berita, 20)
    page_namber = request.GET.get("page")
    page_obj = paginator.get_page(page_namber)
    context = {
        "data": Berita.objects.all(),
        "urldata": "/ berita / data-berita-all /",
        "form": form,
        "countBerita": berita,
        "page_obj": page_obj,
        "urldata": "dashboard / berita / data-berita-all /",
        "activeBerita": True,
    }
    return render(request, "dashboard/data_berita.html", context)


# edit berita
def EditBeritaUser(request):
    session_id_berita = int(request.session.get("id"))
    getBerita = Berita.objects.get(id=session_id_berita)

    referer_meta = request.META.get("HTTP_REFERER", "")

    if "reffere" not in request.session:
        if referer_meta:  # hanya simpan kalau ada referer
            request.session["reffere"] = referer_meta
    else:
        edit_url = f"http://127.0.0.1:8000/berita/form-berita/user/?status=edit&id={session_id_berita}"
        if referer_meta and referer_meta != edit_url:
            request.session["reffere"] = referer_meta

    try:
        if request.method == "POST":
            save = request.POST.get("aksi")
            form = BeritaForm(request.POST, request.FILES, instance=getBerita)
            if form.is_valid():
                form_save = form.save(commit=False)
                #  Jangan timpa jika None
                gambar_1 = form.cleaned_data.get("gambar_1")
                if gambar_1 is not None:
                    form_save.gambar_1 = gambar_1

                gambar_2 = form.cleaned_data.get("gambar_2")
                if gambar_2 is not None:
                    form_save.gambar_2 = gambar_2

                gambar_3 = form.cleaned_data.get("gambar_3")
                if gambar_3 is not None:
                    form_save.gambar_3 = gambar_3

                form_save.save()
                return JsonResponse(
                    {
                        "success": True,
                        "message": "Berita berhasil diperbarui.",
                        "urlReferer": request.session["reffere"],
                    }
                )
            else:
                err = []
                for i in list(form.errors.values()):
                    err.append(i)
                return JsonResponse({"success": False, "messages": err})
        else:
            return JsonResponse({"success": True, "message": "Berita berhasil diubah."})

    except Berita.DoesNotExist:
        return JsonResponse({"success": False, "messages": "Berita tidak ditemukan."})


# form berita tambah dan edit berita
def FormAddEditBerita(request):
    context = None
    if request.user.is_authenticated:
        status_berita = request.GET.get("status")
        if status_berita == "add":
            form = BeritaForm()
            TambahBerita(request)
            context = {
                "form": form,
                "title": "Tambah Berita",
                "urlForm": "/berita/tambah-berita/",
                "status_id": "form-berita",
                "statusForm": "add",
                "title": "Form Berita",
            }

        elif status_berita == "edit":
            idGet = request.GET.get("id")
            id = int(idGet)
            berita = Berita.objects.get(id=id)
            form = BeritaForm(instance=berita)
            request.session["id"] = id
            request.session.save()

            EditBeritaUser(request)
            context = {
                "form": form,
                "key_berita": berita,
                "title": "Edit Berita",
                "urlForm": "/berita/edit-berita/user/",
                "status_id": "form-edit-berita",
                "statusForm": "update",
                "title": "Form Berita",
            }

        else:
            messages.error(request, "Terjadi kesalahan, silakan coba lagi.")
            return redirect("berita:data-berita-all")

        return render(request, "dashboard/form_berita.html", context)
    else:
        messages.error(request, "Anda belum login!.")
        return redirect("website:beranda")


# Tambah berita
def TambahBerita(request):
    if request.user.is_authenticated:
        if request.method == "POST":
            save = request.POST.get("aksi")
            form = BeritaForm(request.POST, request.FILES)
            if form.is_valid():
                berita = form.save(commit=False)
                berita.user = request.user
                if save == "simpan":
                    berita.status = False
                    berita.save()
                    return JsonResponse(
                        {"success": True, "message": "Draf berita berhasil disimpan."}
                    )
                else:
                    berita.status = True
                    berita.save()
                    return JsonResponse(
                        {"success": True, "message": "Berita berhasil di publikasikan."}
                    )
            else:
                err = []
                for i in list(form.errors.values()):
                    err.append(i)
                return JsonResponse({"success": False, "messages": err})
    else:
        messages.error(request, "Anda belum login!.")
        return redirect("website:beranda")


# Edit kategori
def EditKategoriId(request, id):
    kategori = Kategori.objects.get(id=id)
    form = KategoriForm(instance=kategori)
    if request.method == "POST":
        form = KategoriForm(request.POST, instance=kategori)
        if form.is_valid():
            form.save()
            return JsonResponse(
                {
                    "success": True,
                    "kategori": request.POST["kategori"],
                    "message": "Perubahan berhasil di simpan",
                }
            )
        else:
            for i in list(form.errors.values()):
                return JsonResponse(
                    {
                        "success": True,
                        "kategori": request.POST["kategori"],
                        "message": f"Perubahan gagal di simpan \n {i}",
                    }
                )
    context = {
        "urldata": "dashboard / Edit Kategori",
        "form": form,
        "kategori": kategori,
        "url": "/berita/tambah-berita/" + id + "/",
    }
    return render(request, "dashboard/tambah_kategori.html", context)


# Hapus kategori
def HapusKategori(request):
    if request.method == "POST":
        idJson = json.loads(request.body)
        idData = int(idJson.get("id"))
        try:
            kategori = Kategori.objects.get(id=idData)
            kategori.delete()
            return JsonResponse(
                {"success": True, "messages": "Kategori berhasil dihapus."}
            )
        except kategori.DoesNotExist:
            return JsonResponse(
                {"success": False, "messages": "Kategori tidak ditemukan."}
            )


# Tambah kategori
def TambahKategori(request):
    form = KategoriForm()
    kategoriAll = Kategori.objects.all()
    paginator = Paginator(kategoriAll, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    if request.method == "POST":
        form = KategoriForm(request.POST)
        if form.is_valid():
            form.save()
            return JsonResponse(
                {
                    "success": True,
                    "kategori": request.POST["kategori"],
                    "message": "Perubahan berhasil di simpan",
                }
            )
        else:
            for err in list(form.errors.values()):
                return JsonResponse(
                    {
                        "success": True,
                        "kategori": request.POST["kategori"],
                        "message": f"Perubahan gagal di simpan \n {err}",
                    }
                )
    context = {
        "urldata": "dashboard / Tambah Kategori",
        "form": form,
        "page_obj": page_obj,
        "url": "/berita/tambah-kategori/",
    }
    return render(request, "dashboard/tambah_kategori.html", context)
