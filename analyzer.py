from decimal import Decimal

def rupiah(value):
    return "Rp" + f"{int(value):,}".replace(",", ".")

def analyze_transaction(data):
    pokok = data["pokok"]
    total = data["total"]
    tambahan = total - pokok
    persen = (tambahan / pokok * Decimal("100")) if pokok else Decimal("0")

    findings, cautions = [], []
    strong_qardh_indicator = False
    strong_delay_indicator = False
    akad = data["jenis_akad"]

    # Bunga yang menjadi keuntungan yang disyaratkan dalam akad qardh.
    if data["bunga"] > 0:
        if akad == "qardh":
            findings.append({
                "level": "strong",
                "title": "Komponen bunga pada akad qardh",
                "detail": f"Anda mencatat bunga {rupiah(data['bunga'])}. Jika bunga ini diwajibkan sebagai keuntungan atas pinjaman qardh, karakteristiknya termasuk riba qardh dan bertentangan dengan prinsip pengembalian pokok dalam QS. Al-Baqarah ayat 278–279."
            })
            strong_qardh_indicator = True
        else:
            cautions.append({
                "title": "Komponen yang disebut bunga perlu diperiksa berdasarkan akad",
                "detail": f"Tercatat bunga {rupiah(data['bunga'])}. Periksa substansi akad, dasar perhitungan, dan penerima manfaat. Ketentuan qardh tidak boleh diterapkan otomatis pada semua akad."
            })

    if akad == "qardh":
        if data["tambahan_disyaratkan"] == "ya" and data["manfaat_pemberi"] == "ya":
            findings.append({
                "level": "strong",
                "title": "Tambahan disyaratkan dan menjadi manfaat pemberi pinjaman",
                "detail": "Pada akad qardh, tambahan yang disyaratkan sebagai manfaat pemberi pinjaman merupakan indikator kuat riba qardh."
            })
            strong_qardh_indicator = True
        elif data["tambahan_disyaratkan"] == "tidak_tahu" or data["manfaat_pemberi"] == "tidak_tahu":
            cautions.append({
                "title": "Sifat tambahan pada akad qardh belum jelas",
                "detail": "Periksa akad untuk memastikan apakah tambahan diwajibkan sejak awal dan siapa yang menerima manfaatnya."
            })
    elif akad in {"murabahah", "ijarah", "lainnya"}:
        cautions.append({
            "title": "Akad memerlukan pemeriksaan tersendiri",
            "detail": "Murabahah, ijarah, dan akad lainnya memiliki karakteristik berbeda dari qardh. Periksa objek akad, proses transaksi, harga atau ujrah, dan pelaksanaan akad berdasarkan ketentuan masing-masing."
        })
    else:
        cautions.append({
            "title": "Jenis akad belum diketahui",
            "detail": "Tanpa mengetahui akad yang digunakan, status komponen pembayaran belum dapat dinilai secara memadai."
        })

    # Biaya administrasi: harus berhubungan dengan kebutuhan administrasi yang nyata.
    if data["biaya_admin"] > 0:
        if data["dasar_admin"] == "pokok_waktu":
            cautions.append({
                "title": "Biaya administrasi dihitung dari pokok atau waktu",
                "detail": "Dasar tersebut perlu diteliti. Pastikan nominal mencerminkan kebutuhan administrasi yang nyata dan bukan tambahan keuntungan atas pinjaman."
            })
        elif data["dasar_admin"] == "tidak_jelas":
            cautions.append({
                "title": "Dasar biaya administrasi belum jelas",
                "detail": "Minta rincian kebutuhan administrasi, dasar perhitungan, kewajaran biaya, dan bukti biaya yang mendasarinya."
            })
        elif data["dasar_admin"] == "biaya_riil":
            findings.append({
                "level": "info",
                "title": "Biaya administrasi dinyatakan sebagai biaya riil",
                "detail": "Biaya ini tidak otomatis riba apabila benar-benar berkaitan dengan kebutuhan administrasi, wajar, transparan, dan sesuai akad. Pernyataan biaya riil tetap perlu didukung rincian atau bukti."
            })

    # Biaya layanan: periksa jasa nyata, ujrah, transparansi, dan hubungan biaya dengan layanan.
    if data["biaya_layanan"] > 0:
        if data["dasar_layanan"] == "pokok_waktu":
            cautions.append({
                "title": "Biaya layanan dihitung berdasarkan pokok atau waktu",
                "detail": "Periksa apakah terdapat jasa nyata yang diberikan. Biaya yang pada substansinya merupakan tambahan atas utang tidak dapat dibenarkan hanya dengan nama biaya layanan."
            })
        elif data["dasar_layanan"] == "tidak_jelas":
            cautions.append({
                "title": "Dasar biaya layanan belum jelas",
                "detail": "Perlu diketahui jenis jasa, pihak yang memberikan jasa, dasar perhitungan, kewajaran, dan keterbukaan biaya sebelum akad."
            })
        elif data["dasar_layanan"] == "jasa_nyata":
            findings.append({
                "level": "info",
                "title": "Biaya layanan dinyatakan sebagai imbalan jasa",
                "detail": "Biaya dapat dibedakan dari bunga apabila jasa benar-benar diberikan, imbalan wajar dan transparan, serta sesuai akad (ujrah/ijarah). Pastikan biaya bukan keuntungan terselubung dari pinjaman."
            })

    # Denda: bedakan ta'zir dari ta'widh sesuai proposal.
    if data["denda"] > 0:
        if data["penerima_denda"] == "pemberi" and data["tujuan_denda"] == "keuntungan":
            cautions.append({
                "title": "Denda menjadi keuntungan pemberi pinjaman",
                "detail": "Tambahan utang yang muncul karena penundaan pembayaran dan menjadi keuntungan pemberi pinjaman memiliki karakteristik riba nasi'ah/riba jahiliyah. Ini merupakan indikasi serius yang harus dicocokkan dengan akad dan ketentuan syariah."
            })
            strong_delay_indicator = True
        elif data["tujuan_denda"] == "keuntungan":
            cautions.append({
                "title": "Tujuan denda tercatat sebagai keuntungan",
                "detail": "Pastikan siapa penerima manfaat denda. Tambahan karena keterlambatan tidak boleh disamarkan sebagai biaya atau keuntungan; periksa dasar akad dan ketentuan syariah."
            })

        if data["dasar_tawidh"] == "tidak_ada" and data["tujuan_denda"] not in {"sosial", "keuntungan"}:
            cautions.append({
                "title": "Dasar denda belum diklasifikasikan",
                "detail": "Periksa apakah denda merupakan sanksi ta'zir atau ganti rugi ta'widh. Keduanya memiliki syarat dan tujuan yang berbeda dalam proposal."
            })

        if data["dasar_tawidh"] == "berdasarkan_waktu":
            cautions.append({
                "title": "Ganti rugi dihitung berdasarkan lamanya keterlambatan",
                "detail": "Ta'widh dalam proposal ditujukan untuk mengganti kerugian nyata, bukan tambahan keuntungan yang dihitung berdasarkan waktu keterlambatan. Periksa kembali dasar perhitungannya."
            })
        elif data["dasar_tawidh"] == "kerugian_nyata":
            if data["bukti_kerugian"] == "ya" and data["tujuan_denda"] == "biaya_riil":
                findings.append({
                    "level": "info",
                    "title": "Ta'widh dinyatakan berdasarkan kerugian nyata",
                    "detail": "Penggantian kerugian nyata dapat dibedakan dari tambahan keuntungan apabila kerugian benar-benar terjadi, dapat dirinci atau dibuktikan, dan penggantian tidak melampaui kerugian yang relevan."
                })
            else:
                cautions.append({
                    "title": "Dasar ta'widh belum didukung informasi yang cukup",
                    "detail": "Pastikan kerugian benar-benar terjadi, dapat dirinci atau dibuktikan, dan pembayaran hanya mengganti kerugian nyata sesuai ketentuan ta'widh."
                })

        if data["tujuan_denda"] == "sosial" and data["penerima_denda"] == "sosial":
            if data["kondisi_peminjam"] == "mampu_sengaja":
                findings.append({
                    "level": "info",
                    "title": "Denda diarahkan sebagai sanksi ta'zir untuk dana sosial",
                    "detail": "Pola ini sejalan dengan ketentuan sanksi bagi nasabah yang mampu tetapi sengaja menunda pembayaran, sepanjang dana tidak menjadi keuntungan pemberi pinjaman dan penerapannya sesuai Fatwa DSN-MUI Nomor 17/DSN-MUI/IX/2000."
                })
            elif data["kondisi_peminjam"] == "tidak_mampu":
                cautions.append({
                    "title": "Kondisi peminjam tidak menunjukkan penundaan sengaja oleh pihak yang mampu",
                    "detail": "Proposal membedakan nasabah mampu yang sengaja menunda dari nasabah yang tidak mampu karena keadaan memaksa. Jangan menyimpulkan sanksi ta'zir dapat diterapkan tanpa memeriksa kondisi tersebut."
                })
            else:
                cautions.append({
                    "title": "Kondisi peminjam untuk penerapan ta'zir belum diketahui",
                    "detail": "Periksa apakah peminjam sebenarnya mampu tetapi sengaja menunda. Fatwa DSN-MUI Nomor 17/DSN-MUI/IX/2000 menjadi rujukan untuk kondisi tersebut."
                })
        elif data["penerima_denda"] in {"tidak_tahu", "lain"} or data["tujuan_denda"] in {"tidak_tahu", "lain"}:
            cautions.append({
                "title": "Penerima atau tujuan denda belum jelas",
                "detail": "Periksa siapa yang menerima dana denda, tujuan penggunaannya, dan dasar pengenaannya."
            })
        elif data["tujuan_denda"] not in {"sosial", "biaya_riil", "keuntungan"}:
            cautions.append({
                "title": "Denda memerlukan pemeriksaan",
                "detail": "Penilaian denda harus memperhatikan penyebab keterlambatan, kondisi peminjam, tujuan pembayaran, penerima dana, dan ketentuan fatwa yang relevan."
            })

    if data["akad_jelas"] != "ya":
        cautions.append({
            "title": "Dokumen atau ketentuan akad belum jelas",
            "detail": "Periksa perjanjian, hak dan kewajiban para pihak, rincian biaya, serta ketentuan keterlambatan sebelum menarik kesimpulan."
        })

    if tambahan > 0:
        findings.append({
            "level": "info",
            "title": "Terdapat selisih antara pokok dan total pembayaran",
            "detail": f"Selisih tercatat {rupiah(tambahan)} atau {persen:.2f}% dari pokok pinjaman. Selisih bukan bukti tunggal riba; uraikan berdasarkan akad, dasar biaya, dan pihak penerima manfaat."
        })
        komponen = data["bunga"] + data["biaya_admin"] + data["biaya_layanan"] + data["denda"]
        if komponen < tambahan:
            cautions.append({
                "title": "Sebagian selisih pembayaran belum terurai",
                "detail": f"Selisih total lebih besar daripada komponen yang dirinci sebesar {rupiah(tambahan - komponen)}. Periksa biaya lain atau rincian yang belum dimasukkan."
            })
        elif komponen > tambahan:
            cautions.append({
                "title": "Rincian komponen tidak cocok dengan total pembayaran",
                "detail": f"Jumlah komponen yang dimasukkan lebih besar daripada selisih total sebesar {rupiah(komponen - tambahan)}. Periksa nominal atau kemungkinan penghitungan ganda."
            })

    if strong_qardh_indicator:
        status = "Indikasi kuat riba pada karakteristik yang dilaporkan"
        status_type = "danger"
        summary = "Data menunjukkan bunga atau tambahan yang disyaratkan dan menjadi manfaat pemberi pinjaman pada akad qardh. Cocokkan kembali dengan dokumen akad dan mintalah penilaian ahli syariah."
    elif strong_delay_indicator or cautions:
        status = "Memerlukan pemeriksaan lebih lanjut"
        status_type = "warning"
        summary = "Terdapat komponen atau informasi yang perlu ditelaah berdasarkan akad, penyebab, tujuan pembayaran, dan pihak penerima manfaat. Hasil ini belum dapat menyatakan transaksi bebas dari riba."
    else:
        status = "Tidak ditemukan indikasi dari indikator yang diperiksa"
        status_type = "success"
        summary = "Berdasarkan jawaban yang dimasukkan, aturan pemeriksaan awal tidak menemukan indikator kuat. Hasil ini bukan pernyataan bahwa transaksi pasti halal atau bebas riba."

    return {
        "status": status,
        "status_type": status_type,
        "summary": summary,
        "tambahan": tambahan,
        "persentase": persen,
        "findings": findings,
        "cautions": cautions,
    }
