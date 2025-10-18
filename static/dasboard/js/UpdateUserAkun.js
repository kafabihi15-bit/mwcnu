



// delete user

document.querySelectorAll(".delete-button").forEach(button => {
      button.addEventListener("click", function(event) {
          event.preventDefault();  // Mencegah aksi default tombol
          const dataId = this.getAttribute("data-id");
          const urldata = this.getAttribute("data-url");
          const CSRFToken = document.querySelector('meta[name="csrf-token"]').getAttribute('content');
          console.log(CSRFToken);
          // SweetAlert Konfirmasi
          Swal.fire({
              title: "Kamu yakin?",
              text: "Ingin menghapus data ini",
              icon: "warning",
              showCancelButton: true,
              confirmButtonText: "iya, hapus!",
              cancelButtonText: "Tidak, cancel!",
              reverseButtons: true
          }).then((result) => {
              if (result.isConfirmed) {
                  // Jika konfirmasi, kirim AJAX ke server
                  fetch(urldata, {
                      method: "POST",
                      headers: {
                          "Content-Type": "application/json",
                          "X-CSRFToken": CSRFToken
                      },
                      body: JSON.stringify({ 'id': dataId })
                  })
                  .then(response => response.json())
                  .then(data => {
                      if (data.status) {
                          Swal.fire("Deleted!", "File Anda telah dihapus.", "success").then(() => {
                              // Memuat ulang halaman setelah SweetAlert ditutup
                              location.reload();
                          });
                      } else {
                          Swal.fire("Error!", "Terjadi kesalahan saat menghapus file.", "error");
                          location.reload();
                      }
                  }).catch(error => {
                    alert('Terjadi kesalahan' + error);
                  })
              } else {
                  Swal.fire("Cancelled Succes", "File imajinasimu aman :)", "error");
              }
          });
  
          
      });
  });
