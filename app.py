import os
import secrets
from decimal import Decimal, InvalidOperation
from flask import Flask, render_template, request, session, redirect, url_for, flash
from analyzer import analyze_transaction

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-this-key")
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "false").lower() == "true",
    MAX_CONTENT_LENGTH=1 * 1024 * 1024,
)

@app.before_request
def ensure_csrf_token():
    if "_csrf_token" not in session:
        session["_csrf_token"] = secrets.token_urlsafe(32)

@app.context_processor
def inject_csrf():
    return {"csrf_token": session.get("_csrf_token", "")}

def parse_money(form, key, label):
    raw = (form.get(key) or "").strip().replace(".", "").replace(",", "")
    if not raw:
        raise ValueError(f"{label} wajib diisi.")
    try:
        value = Decimal(raw)
    except InvalidOperation:
        raise ValueError(f"{label} harus berupa angka bulat dalam rupiah.")
    if not value.is_finite() or value < 0:
        raise ValueError(f"{label} tidak boleh negatif atau tidak valid.")
    if value != value.to_integral_value():
        raise ValueError(f"{label} harus berupa angka rupiah tanpa desimal.")
    return value

def parse_choice(form, key, allowed, label):
    value = (form.get(key) or "").strip()
    if value not in allowed:
        raise ValueError(f"Pilihan {label} tidak valid.")
    return value

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/landasan")
def landasan():
    return render_template("landasan.html")

@app.get("/edukasi")
def edukasi():
    return render_template("edukasi.html")

@app.get("/panduan")
def panduan():
    return render_template("panduan.html")

@app.get("/tentang")
def tentang():
    return render_template("tentang.html")

@app.route("/cek", methods=["GET", "POST"])
def cek():
    if request.method == "GET":
        return render_template("cek.html")

    if not secrets.compare_digest(request.form.get("csrf_token", ""), session.get("_csrf_token", "")):
        flash("Sesi formulir tidak valid. Silakan muat ulang halaman dan coba kembali.", "error")
        return redirect(url_for("cek"))

    try:
        platform = (request.form.get("nama_platform") or "").strip()[:100]
        if not platform:
            raise ValueError("Nama platform atau keterangan transaksi wajib diisi.")

        akad = parse_choice(request.form, "jenis_akad",
                            {"qardh", "murabahah", "ijarah", "lainnya", "tidak_diketahui"}, "akad")
        jangka = int(request.form.get("jangka_waktu", "0"))
        if not 1 <= jangka <= 600:
            raise ValueError("Jangka waktu harus antara 1 sampai 600 bulan.")

        data = {
            "platform": platform,
            "jenis_pinjaman": parse_choice(request.form, "jenis_pinjaman",
                {"konvensional", "syariah", "tidak_diketahui"}, "jenis pinjaman"),
            "jenis_akad": akad,
            "jangka_waktu": jangka,
            "pokok": parse_money(request.form, "pokok", "Pokok pinjaman"),
            "total": parse_money(request.form, "total", "Total pembayaran"),
            "bunga": parse_money(request.form, "bunga", "Bunga"),
            "biaya_admin": parse_money(request.form, "biaya_admin", "Biaya administrasi"),
            "biaya_layanan": parse_money(request.form, "biaya_layanan", "Biaya layanan"),
            "denda": parse_money(request.form, "denda", "Denda keterlambatan"),
            "tambahan_disyaratkan": parse_choice(request.form, "tambahan_disyaratkan",
                {"ya", "tidak", "tidak_tahu"}, "tambahan dalam akad"),
            "manfaat_pemberi": parse_choice(request.form, "manfaat_pemberi",
                {"ya", "tidak", "tidak_tahu"}, "manfaat pemberi pinjaman"),
            "dasar_admin": parse_choice(request.form, "dasar_admin",
                {"biaya_riil", "pokok_waktu", "tidak_jelas", "tidak_ada"}, "dasar biaya administrasi"),
            "dasar_layanan": parse_choice(request.form, "dasar_layanan",
                {"jasa_nyata", "pokok_waktu", "tidak_jelas", "tidak_ada"}, "dasar biaya layanan"),
            "penerima_denda": parse_choice(request.form, "penerima_denda",
                {"pemberi", "sosial", "lain", "tidak_tahu", "tidak_ada"}, "penerima denda"),
            "tujuan_denda": parse_choice(request.form, "tujuan_denda",
                {"keuntungan", "biaya_riil", "sosial", "lain", "tidak_tahu", "tidak_ada"}, "tujuan denda"),
            "kondisi_peminjam": parse_choice(request.form, "kondisi_peminjam",
                {"mampu_sengaja", "tidak_mampu", "lain", "tidak_tahu"}, "kondisi peminjam"),
            "dasar_tawidh": parse_choice(request.form, "dasar_tawidh",
                {"tidak_ada", "kerugian_nyata", "berdasarkan_waktu", "tidak_jelas"}, "dasar ta'widh"),
            "bukti_kerugian": parse_choice(request.form, "bukti_kerugian",
                {"ya", "tidak", "tidak_tahu", "tidak_ada"}, "bukti kerugian"),
            "akad_jelas": parse_choice(request.form, "akad_jelas",
                {"ya", "tidak", "tidak_tahu"}, "kejelasan akad"),
            "catatan": (request.form.get("catatan") or "").strip()[:1000],
        }

        if data["pokok"] <= 0:
            raise ValueError("Pokok pinjaman harus lebih besar dari nol.")
        if data["total"] < data["pokok"]:
            raise ValueError("Total pembayaran tidak boleh lebih kecil daripada pokok pinjaman.")

        result = analyze_transaction(data)
        return render_template("hasil.html", data=data, result=result)

    except (ValueError, InvalidOperation) as exc:
        flash(str(exc), "error")
        return redirect(url_for("cek"))

@app.errorhandler(413)
def too_large(_error):
    return "Permintaan terlalu besar.", 413

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
