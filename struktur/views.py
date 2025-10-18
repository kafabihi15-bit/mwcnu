from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Jabatan, Anggota,VisiMisi
from .forms import FormVisiMisi
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import ProgramKerja
from .forms import FormProgramKerja
from django.http import JsonResponse

# ===================== Program kerja =====================
def programKerjaFormHapus(request, pk=None):
    try:
        program = get_object_or_404(ProgramKerja, pk=pk)
        program.delete()
        return JsonResponse({"success": True, "message": "Program kerja berhasil dihapus."})
    except ProgramKerja.DoesNotExist:
        return JsonResponse({"success": True, "message": "Program kerja tidak ditemukan."})
    
def programKerjaFormEdit(request, pk=None):
    """
    View untuk tambah/edit Program Kerja organisasi.
    Jika pk ada → mode edit, kalau tidak → mode tambah.
    """
    instance = ProgramKerja.objects.get(pk=pk)
    if request.method == "POST":
        form = FormProgramKerja(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Program kerja berhasil disimpan.")
            return redirect("struktur:programKerjaFormView")
        else:
            messages.error(request, "Terjadi kesalahan saat menyimpan data.")
    else:
        form = FormProgramKerja(instance=instance)

    context = {
        "form": form,
        "urldata": "Profil / Program Kerja",
    }
    return render(request, "struktur/form_program_kerja.html", context)
def programKerjaFormView(request):
    """
    View untuk tambah/edit Program Kerja organisasi.
    Jika pk ada → mode edit, kalau tidak → mode tambah.
    """
    if request.method == "POST":
        form = FormProgramKerja(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Program kerja berhasil disimpan.")
            return redirect("struktur:programKerjaFormView")
        else:
            messages.error(request, "Terjadi kesalahan saat menyimpan data.")
    else:
        form = FormProgramKerja()

    context = {
        "form": form,
        "urldata": "Profil / Program Kerja",
    }
    return render(request, "struktur/form_program_kerja.html", context)


def programKerjaListView(request):
    """
    View untuk menampilkan daftar program kerja.
    """
    programs = ProgramKerja.objects.all()
    ountProgramKerja = programs.count()
    context = {
        "programs": programs,
        "urldata": "Profil / Daftar Program Kerja",
        "ountProgramKerja":ountProgramKerja
    }
    return render(request, "struktur/programKerja.html", context)

# ===================== VISI & MISI =====================
def visiMisiViews(request):
    visi_misi = VisiMisi.objects.last()
    print(visi_misi,'data visi misi')
    content={
        'urldata': 'Profil / Visi & Misi',
        'visiMisi': visi_misi
    }
    return render(request,'struktur/visi-misi.html',content)
def visiMisiFormView(request):
    # Ambil data pertama jika sudah ada (agar tidak membuat duplikat)
    instance = VisiMisi.objects.first()

    if request.method == "POST":
        form = FormVisiMisi(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Visi dan Misi berhasil disimpan.")
            return redirect("struktur:visiMisiFormView")
        else:
            messages.error(request, "Terjadi kesalahan saat menyimpan data.")
    else:
        form = FormVisiMisi(instance=instance)
    content = {"form": form, "urldata": "Profil / Form Visi & Misi",
               'urldata2': "Profil / Visi & Misi"}

    return render(request, "struktur/form_visi_misi.html",content )

# ===================== JABATAN =====================
def strukturPengurusViews(request):
    # Ambil semua jabatan dengan relasi yang diperlukan
    jabatan_root = Jabatan.objects.filter(parent__isnull=True).prefetch_related(
        'bawahan__anggota',
        'anggota'
    )
    
    # Fungsi rekursif untuk membangun tree
    def build_tree(jabatan):
        children = []
        for child in jabatan.bawahan.all():
            children.append(build_tree(child))
        
        # Ambil anggota untuk jabatan ini
        anggota_list = list(jabatan.anggota.all().values_list('nama', flat=True))
        
        return {
            'id': jabatan.id,
            'nama': jabatan.nama,
            'anggota': anggota_list,
            'children': children
        }
    
    tree_data = []
    for root in jabatan_root:
        tree_data.append(build_tree(root))
    
    context = {
        'urldata': 'Struktur Organisasi',
        'tree_data': tree_data,
        'jabatan_list': Jabatan.objects.all(),
        'anggota_list': Anggota.objects.select_related('jabatan').all()
    }
    
    return render(request, 'struktur/strukturPengurus.html', context)


def jabatan_list(request):
    jabatans = Jabatan.objects.select_related("parent").all()
    anggotas = Anggota.objects.select_related("jabatan").all()
    return render(request, "struktur/jabatan_list.html", {"jabatans": jabatans, "anggotas": anggotas,'urldata':'Dashboard / Data Struktur'})


def jabatan_create(request):
    if request.method == "POST":
        nama = request.POST.get("nama")
        parent_id = request.POST.get("parent")

        parent = Jabatan.objects.get(id=parent_id) if parent_id else None
        Jabatan.objects.create(nama=nama, parent=parent)

        messages.success(request, "Jabatan berhasil ditambahkan!")
        return redirect("struktur:jabatan_list")

    jabatans = Jabatan.objects.all()
    return render(request, "struktur/jabatan_form.html", {"jabatans": jabatans,'urldata':'Dashboard / Form Jabatan'})


def jabatan_edit(request, id):
    jabatan = get_object_or_404(Jabatan, id=id)

    if request.method == "POST":
        jabatan.nama = request.POST.get("nama")
        parent_id = request.POST.get("parent")
        jabatan.parent = Jabatan.objects.get(id=parent_id) if parent_id else None
        jabatan.save()
        messages.success(request, "Jabatan berhasil diperbarui!")
        return redirect("struktur:jabatan_list")

    jabatans = Jabatan.objects.exclude(id=jabatan.id)
    return render(
        request, "struktur/jabatan_form.html", {"jabatan": jabatan, "jabatans": jabatans,'urldata':'Dashboard / Form Jabatan'}
    )


def jabatan_delete(request, id):
    jabatan = get_object_or_404(Jabatan, id=id)
    jabatan.delete()
    messages.success(request, "Jabatan berhasil dihapus!")
    return redirect("struktur:jabatan_list")


# ===================== ANGGOTA =====================



def anggota_create(request):
    if request.method == "POST":
        nama = request.POST.get("nama")
        jabatan_id = request.POST.get("jabatan")

        jabatan = get_object_or_404(Jabatan, id=jabatan_id)
        Anggota.objects.create(nama=nama, jabatan=jabatan, foto=request.FILES.get("foto"), moto=request.POST.get("moto"))

        messages.success(request, "Anggota berhasil ditambahkan!")
        return redirect("struktur:jabatan_list")

    jabatans = Jabatan.objects.all()
    return render(request, "struktur/anggota_form.html", {"jabatans": jabatans,'urldata':'Dashboard / Form Anggota'})


def anggota_edit(request, id):
    anggota = get_object_or_404(Anggota, id=id)

    if request.method == "POST":
        anggota.nama = request.POST.get("nama")
        jabatan_id = request.POST.get("jabatan")
        anggota.jabatan = get_object_or_404(Jabatan, id=jabatan_id)
        anggota.foto = request.FILES.get("foto")
        anggota.moto = request.POST.get("moto")
        anggota.save()
        messages.success(request, "Anggota berhasil diperbarui!")
        return redirect("struktur:jabatan_list")

    jabatans = Jabatan.objects.all()
    return render(
        request, "struktur/anggota_form.html", {"anggota": anggota, "jabatans": jabatans,'urldata':'Dashboard / Form Anggota'}
    )


def anggota_delete(request, id):
    anggota = get_object_or_404(Anggota, id=id)
    anggota.delete()
    messages.success(request, "Anggota berhasil dihapus!")
    return redirect("struktur:anggota_list")
