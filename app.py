from datetime import datetime
from urllib.parse import quote
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__, static_folder=".", static_url_path="")

# Nomor WhatsApp Penjual (wajib diawali kode negara 62 tanpa + atau spasi)
NOMOR_PENJUAL = "6285641169129"

# Data harga menu & topping yang dikelola oleh Python
HARGA_MIE_AYAM = 10000
HARGA_CEKER = 2000
HARGA_KERUPUK = 2000
BIAYA_ONGKIR_DELIVERY = 5000

# Penghitung nomor pesanan otomatis
order_counter = 1


def format_rupiah(angka: int) -> str:
    """Mengubah angka menjadi format Rupiah (contoh: Rp 10.000)."""
    return f"Rp {int(angka):,}".replace(",", ".")


# Seluruh tampilan 5 layar persis seperti aplikasi_bakso.html sebelumnya
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0">
    <title>Miyoline - Pesan Antar (Python Flask)</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
    <style>
        *, *::before, *::after {
            box-sizing: border-box;
        }
        html, body {
            font-family: 'Plus Jakarta Sans', sans-serif;
            background-color: #ffffff;
            margin: 0;
            padding: 0;
            width: 100%;
            min-height: 100dvh;
            -webkit-text-size-adjust: 100%;
        }
        .phone-frame {
            width: 100%;
            min-height: 100dvh;
            background-color: #ffffff;
            position: relative;
            overflow-x: hidden;
            display: flex;
            flex-direction: column;
        }
        .screen {
            display: none;
            width: 100%;
            flex: 1 0 auto;
            min-height: 100dvh;
            flex-direction: column;
            animation: fadeIn 0.25s ease-out;
        }
        .screen.active {
            display: flex;
        }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(8px); }
            to { opacity: 1; transform: translateY(0); }
        }
    </style>
</head>
<body>

<div class="phone-frame">

    <!-- LAYAR 1: TAMPILAN AWAL -->
    <div id="screen-1" class="screen active bg-gradient-to-b from-orange-500 via-red-500 to-red-600 text-white p-6 justify-between">
        <div class="flex justify-center pt-4">
            <span class="bg-white/20 backdrop-blur-sm text-[11px] font-bold tracking-widest uppercase px-4 py-1.5 rounded-full">
                BUKA SETIAP HARI SENIN-SABTU 
            </span>
        </div>

        <div class="flex flex-col items-center text-center my-auto py-6">
            <div class="w-44 h-44 rounded-full overflow-hidden mb-6 shadow-xl border-4 border-white/30 bg-white/15">
                <img src="/static/foto1.png" alt="Foto Mie Ayam" class="w-full h-full object-cover">
            </div>

            <h1 class="text-4xl font-extrabold tracking-tight mb-2">Miyoline</h1>
            <p class="text-orange-100 text-sm max-w-xs leading-relaxed">
                Nikmati semangkuk mie ayam asli Wonogiri dengan rasa yang menggugah selera langsung di rumah Anda.
            </p>
        </div>

        <div class="w-full mb-3">
            <button onclick="goToScreen(2)" class="w-full bg-yellow-400 hover:bg-yellow-300 active:scale-95 text-gray-900 font-extrabold text-lg py-4 rounded-2xl shadow-xl transition-all flex items-center justify-center gap-2">
                <span>Mulai</span>
                <i class="fa-solid fa-arrow-right"></i>
            </button>
        </div>
    </div>

    <!-- LAYAR 2: HALAMAN UTAMA MENU -->
    <div id="screen-2" class="screen bg-gray-50 overflow-y-auto">
        <div class="bg-red-600 text-white p-6 pb-8 rounded-b-3xl shadow-md">
            <div class="flex justify-between items-center mb-4">
                <div>
                    <p class="text-xs text-red-200 font-medium">Selamat Datang di</p>
                    <h2 class="text-2xl font-extrabold">Layanan Pesan Antar Mie Ayam (MIYOLINE)</h2>
                </div>
                <button onclick="goToScreen(1)" class="w-10 h-10 bg-white/15 rounded-xl flex items-center justify-center hover:bg-white/25" title="Kembali ke Awal">
                    <i class="fa-solid fa-house text-sm"></i>
                </button>
            </div>
            <div class="flex items-center gap-3 text-xs bg-red-700/60 p-3 rounded-2xl">
                <span class="flex items-center gap-1 text-yellow-300 font-semibold">
                    <i class="fa-solid fa-star"></i> 4.9 (1.2rb+ Ulasan)
                </span>
                <span class="text-red-200">|</span>
                <span class="flex items-center gap-1">
                    <i class="fa-solid fa-clock text-yellow-300"></i> 20–30 Menit
                </span>
            </div>
        </div>

        <div class="p-6 flex-grow flex flex-col justify-between gap-6">
            <div>
                <div class="bg-white rounded-3xl p-4 shadow-sm border border-gray-100 mb-5">
                    <div class="relative rounded-2xl overflow-hidden bg-orange-100 h-44 flex items-center justify-center mb-4">
                        <img src="/static/foto5.png" 
                             alt="Mie Ayam Spesial"
                             class="w-full h-full object-cover"
                             onerror="this.onerror=null; this.src='https://placehold.co/600x400/ea580c/ffffff?text=Pasang+Foto+Sendiri+(foto-mie-ayam.jpg)';">
                        <span class="absolute top-3 left-3 bg-red-600 text-white text-xs font-bold px-3 py-1 rounded-full shadow">
                            Terlaris!
                        </span>
                    </div>
                    <div class="flex justify-between items-start">
                        <div>
                            <h3 class="text-lg font-bold text-gray-800">Mie Ayam Wonogiri</h3>
                            <p class="text-xs text-gray-500 mt-1">Mie ayam yang disajikan hangat dengan rasa gurih dan kuah kaldu yang nikmat.</p>
                        </div>
                    </div>
                    <div class="mt-4 pt-3 border-t border-gray-100 flex justify-between items-center">
                        <div>
                            <span class="text-xs text-gray-400 block">Harga</span>
                            <span class="text-lg font-extrabold text-red-600">Rp 10.000</span>
                        </div>
                        <span class="text-xs bg-green-100 text-green-700 font-semibold px-2.5 py-1 rounded-lg">
                            <i class="fa-solid fa-check-circle mr-1"></i>Tersedia
                        </span>
                    </div>
                </div>

                <!-- List Terpisah 1: Daftar Menu -->
                <h4 class="text-sm font-bold text-gray-700 mb-2">Daftar Menu:</h4>
                <div class="grid grid-cols-1 gap-2.5 text-xs mb-4">
                    <div class="bg-white p-3 rounded-xl border border-gray-200 flex items-center justify-between">
                        <div class="flex items-center gap-2.5">
                            <img src="/static/foto6.png" alt="Mie Ayam" class="w-11 h-11 rounded-lg object-cover shrink-0">
                            <div>
                                <p class="font-bold text-gray-800">Mie Ayam</p>
                                <p class="text-gray-500">Porsi hangat siap santap</p>
                            </div>
                        </div>
                        <span class="font-extrabold text-red-600 text-sm">Rp 10.000</span>
                    </div>
                </div>

                <!-- List Terpisah 2: Daftar Topping -->
                <h4 class="text-sm font-bold text-gray-700 mb-2">Daftar Topping:</h4>
                <div class="grid grid-cols-2 gap-2.5 text-xs">
                    <div class="bg-white p-3 rounded-xl border border-gray-200 flex items-center gap-2.5">
                        <img src="/static/foto3.png" alt="Ceker" class="w-11 h-11 rounded-lg object-cover shrink-0">
                        <div>
                            <p class="font-bold text-gray-800">Ceker</p>
                            <p class="font-semibold text-red-600">Rp 2.000</p>
                        </div>
                    </div>
                    <div class="bg-white p-3 rounded-xl border border-gray-200 flex items-center gap-2.5">
                        <img src="/static/foto4.png" alt="Kerupuk" class="w-11 h-11 rounded-lg object-cover shrink-0">
                        <div>
                            <p class="font-bold text-gray-800">Kerupuk</p>
                            <p class="font-semibold text-red-600">Rp 2.000</p>
                        </div>
                    </div>
                </div>
            </div>

            <button onclick="goToScreen(3)" class="w-full bg-red-600 hover:bg-red-700 active:scale-95 text-white font-bold text-base py-4 rounded-2xl shadow-lg transition-all flex items-center justify-center gap-2">
                <i class="fa-solid fa-bag-shopping"></i>
                <span>Pesan Sekarang</span>
            </button>
        </div>
    </div>

    <!-- LAYAR 3: FORM PEMESANAN -->
    <div id="screen-3" class="screen bg-gray-50 overflow-y-auto">
        <div class="bg-white px-6 py-4 border-b border-gray-200 flex items-center gap-3 sticky top-0 z-10">
            <button onclick="goToScreen(2)" class="w-9 h-9 rounded-full bg-gray-100 hover:bg-gray-200 flex items-center justify-center text-gray-700">
                <i class="fa-solid fa-chevron-left"></i>
            </button>
            <div>
                <h2 class="text-lg font-extrabold text-gray-800">Isi Form Pesanan</h2>
                <p class="text-xs text-gray-500">Pilih menu, jumlah, lalu lengkapi data</p>
            </div>
        </div>

        <form id="orderForm" onsubmit="handleOrderSubmit(event)" class="p-6 flex-grow flex flex-col justify-between">
            <div class="space-y-4">
                <!-- 1. Pilih Menu Terlebih Dahulu -->
                <div>
                    <label class="block text-xs font-bold text-gray-700 uppercase tracking-wider mb-1.5">
                        <i class="fa-solid fa-bowl-food text-red-500 mr-1"></i> 1. Pilih Menu
                    </label>
                    <select id="inputMenu" onchange="updateLivePrice()" class="w-full px-4 py-3 rounded-xl border border-gray-300 focus:border-red-500 focus:ring-2 focus:ring-red-200 outline-none text-sm bg-white">
                        <option value="Mie Ayam|10000">Mie Ayam - Rp 10.000</option>
                    </select>
                </div>

                <!-- 2. Mau Beli Berapa -->
                <div>
                    <label class="block text-xs font-bold text-gray-700 uppercase tracking-wider mb-1.5">
                        <i class="fa-solid fa-hashtag text-red-500 mr-1"></i> 2. Jumlah pesanan
                    </label>
                    <div class="flex items-center gap-3">
                        <button type="button" onclick="changeQty(-1)" class="w-12 h-12 rounded-xl bg-gray-200 hover:bg-gray-300 active:scale-95 font-bold text-lg text-gray-700 flex items-center justify-center">
                            -
                        </button>
                        <input type="number" id="inputJumlah" value="1" min="1" max="50" onchange="updateLivePrice()" class="w-full text-center py-3 rounded-xl border border-gray-300 font-bold text-base outline-none focus:border-red-500">
                        <button type="button" onclick="changeQty(1)" class="w-12 h-12 rounded-xl bg-gray-200 hover:bg-gray-300 active:scale-95 font-bold text-lg text-gray-700 flex items-center justify-center">
                            +
                        </button>
                    </div>
                </div>

                <!-- 3. Nama Pemesan -->
                <div>
                    <label class="block text-xs font-bold text-gray-700 uppercase tracking-wider mb-1.5">
                        <i class="fa-solid fa-user text-red-500 mr-1"></i> 3. Nama Pemesan
                    </label>
                    <input type="text" id="inputNama" required placeholder="Contoh: Rina Sari" class="w-full px-4 py-3 rounded-xl border border-gray-300 focus:border-red-500 focus:ring-2 focus:ring-red-200 outline-none text-sm bg-white">
                </div>

                <!-- 4. Metode Kirim -->
                <div>
                    <label class="block text-xs font-bold text-gray-700 uppercase tracking-wider mb-1.5">
                        <i class="fa-solid fa-motorcycle text-red-500 mr-1"></i> 4. Metode Kirim
                    </label>
                    <select id="inputMetode" onchange="toggleAddressField()" class="w-full px-4 py-3 rounded-xl border border-gray-300 focus:border-red-500 focus:ring-2 focus:ring-red-200 outline-none text-sm bg-white">
                        <option value="Delivery (Antar Kurir)">Delivery (Antar Kurir)</option>
                        <option value="Pick Up (Ambil di Tempat)">Pick Up (Ambil di Tempat)</option>
                    </select>
                </div>

                <!-- 5. Alamat Pengantaran -->
                <div id="addressContainer">
                    <label class="block text-xs font-bold text-gray-700 uppercase tracking-wider mb-1.5">
                        <i class="fa-solid fa-location-dot text-red-500 mr-1"></i> 5. Alamat Pengantaran
                    </label>
                    <textarea id="inputAlamat" rows="2" required placeholder="Masukkan alamat lengkap atau patokan..." class="w-full px-4 py-2.5 rounded-xl border border-gray-300 focus:border-red-500 focus:ring-2 focus:ring-red-200 outline-none text-sm bg-white"></textarea>
                    <p id="addressError" class="hidden text-xs text-red-600 font-semibold mt-1">
                        <i class="fa-solid fa-circle-exclamation mr-1"></i>Silakan isi alamat pengantaran terlebih dahulu!
                    </p>
                </div>
            </div>

            <div class="mt-6 pt-4 border-t border-gray-200">
                <div class="flex justify-between items-center mb-3 text-sm">
                    <span class="text-gray-500">Subtotal Item Ini:</span>
                    <span id="liveSubtotal" class="font-extrabold text-gray-800 text-base">Rp 10.000</span>
                </div>
                <button type="submit" class="w-full bg-red-600 hover:bg-red-700 active:scale-95 text-white font-bold text-base py-4 rounded-2xl shadow-lg transition-all flex items-center justify-center gap-2">
                    <span>Lanjut</span>
                    <i class="fa-solid fa-arrow-right"></i>
                </button>
            </div>
        </form>
    </div>

    <!-- LAYAR 4: KONFIRMASI TAMBAH TOPPING -->
    <div id="screen-4" class="screen bg-gray-900/75 backdrop-blur-sm p-6 justify-center items-center">
        <div class="bg-white w-full rounded-3xl p-6 shadow-2xl text-center">
            <div class="w-16 h-16 bg-amber-100 text-amber-600 rounded-2xl flex items-center justify-center mx-auto mb-4 text-2xl">
                <i class="fa-solid fa-utensils"></i>
            </div>
            <h2 class="text-xl font-extrabold text-gray-800 mb-1">Ingin tambah topping?</h2>
            <p class="text-xs text-gray-500 mb-4">
                Pilih topping tambahan sesuai selera (Ceker Rp 2.000 / Kerupuk Rp 2.000).
            </p>

            <div id="cartPreviewBox" class="bg-orange-50 border border-orange-200 rounded-2xl p-3.5 text-left text-xs text-gray-700 mb-4 max-h-32 overflow-y-auto space-y-1.5"></div>

            <!-- Panel khusus pilih topping saja -->
            <div id="toppingPickerBox" class="hidden bg-amber-50 border border-amber-200 rounded-2xl p-3.5 text-left mb-5 space-y-3">
                <p class="text-xs font-bold text-amber-900">Pilih Topping Tambahan:</p>
                <div class="flex items-center gap-2.5">
                    <img src="/static/foto3.png" alt="Ceker" class="w-9 h-9 rounded-lg object-cover">
                    <div>
                        <p class="text-xs sm:text-sm font-bold text-gray-800">Ceker</p>
                        <p class="text-[11px] sm:text-xs text-red-600 font-semibold">Rp 2.000 / porsi</p>
                    </div>
                    <div class="flex items-center gap-2">
                        <button type="button" onclick="changeToppingQty('ceker', -1)" class="w-7 h-7 rounded-lg bg-gray-200 font-bold text-sm">-</button>
                        <span id="qtyCeker" class="w-5 text-center text-xs font-extrabold">0</span>
                        <button type="button" onclick="changeToppingQty('ceker', 1)" class="w-7 h-7 rounded-lg bg-amber-500 text-white font-bold text-sm">+</button>
                    </div>
                </div>
                <div class="flex items-center gap-2.5">
                    <img src="/static/foto4.png" alt="Kerupuk" class="w-9 h-9 rounded-lg object-cover">
                    <div>
                        <p class="text-xs sm:text-sm font-bold text-gray-800">Kerupuk</p>
                        <p class="text-[11px] sm:text-xs text-red-600 font-semibold">Rp 2.000 / porsi</p>
                    </div>
                    <div class="flex items-center gap-2">
                        <button type="button" onclick="changeToppingQty('kerupuk', -1)" class="w-7 h-7 rounded-lg bg-gray-200 font-bold text-sm">-</button>
                        <span id="qtyKerupuk" class="w-5 text-center text-xs font-extrabold">0</span>
                        <button type="button" onclick="changeToppingQty('kerupuk', 1)" class="w-7 h-7 rounded-lg bg-amber-500 text-white font-bold text-sm">+</button>
                    </div>
                </div>
                <button type="button" onclick="saveToppingOnly()" class="w-full py-2.5 rounded-xl bg-amber-600 hover:bg-amber-700 text-white font-bold text-xs shadow">
                    Simpan Topping ke Pesanan
                </button>
            </div>

            <div id="toppingChoiceButtons" class="grid grid-cols-2 gap-3">
                <button type="button" onclick="openToppingPicker()" class="py-3.5 px-4 rounded-2xl border-2 border-red-600 text-red-600 hover:bg-red-50 active:scale-95 font-bold text-sm transition-all">
                    Ya, Tambah
                </button>
                <button type="button" onclick="finishOrder()" class="py-3.5 px-4 rounded-2xl bg-red-600 hover:bg-red-700 text-white active:scale-95 font-bold text-sm shadow-md transition-all">
                    Tidak, Selesai
                </button>
            </div>
        </div>
    </div>

    <!-- LAYAR 5: TERIMA KASIH & STRUK -->
    <div id="screen-5" class="screen bg-gray-100 overflow-y-auto p-5 justify-between">
        <div>
            <div class="text-center mb-4 pt-1">
                <div class="w-14 h-14 bg-green-100 text-green-600 rounded-full flex items-center justify-center mx-auto mb-2 text-2xl shadow-sm">
                    <i class="fa-solid fa-check"></i>
                </div>
                <h2 class="text-2xl font-extrabold text-gray-800">Terima Kasih!</h2>
                <p class="text-xs text-gray-500">Pesanan mie ayam Anda sedang diproses</p>
            </div>

            <div class="bg-white rounded-2xl p-5 shadow-sm border border-dashed border-gray-300 text-xs text-gray-700">
                <div class="text-center border-b border-dashed border-gray-200 pb-3 mb-3">
                    <h3 class="font-extrabold text-base text-gray-900 tracking-wide">STRUK MIYOLINE</h3>
                    <p class="text-gray-400 text-[11px]" id="receiptOrderId">Order #MIE-001</p>
                    <p class="text-gray-400 text-[11px]" id="receiptDate"></p>
                </div>

                <div class="space-y-1.5 mb-3 pb-3 border-b border-dashed border-gray-200">
                    <div class="flex justify-between">
                        <span class="text-gray-500">Pemesan:</span>
                        <span class="font-bold text-gray-800" id="receiptName">-</span>
                    </div>
                    <div class="flex justify-between">
                        <span class="text-gray-500">Metode:</span>
                        <span class="font-semibold text-gray-800" id="receiptMethod">-</span>
                    </div>
                    <div id="receiptAddressRow" class="flex justify-between gap-4">
                        <span class="text-gray-500 shrink-0">Alamat:</span>
                        <span class="font-medium text-gray-800 text-right" id="receiptAddress">-</span>
                    </div>
                </div>

                <div id="receiptItems" class="space-y-2 mb-3 pb-3 border-b border-dashed border-gray-200"></div>

                <div class="space-y-1 text-xs">
                    <div class="flex justify-between text-gray-500">
                        <span>Subtotal</span>
                        <span id="receiptSubtotal">Rp 0</span>
                    </div>
                    <div class="flex justify-between text-gray-500">
                        <span>Biaya Ongkir</span>
                        <span id="receiptDeliveryFee">Rp 5.000</span>
                    </div>
                    <div class="flex justify-between text-base font-extrabold text-gray-900 pt-2 border-t border-gray-200">
                        <span>Total Bayar</span>
                        <span class="text-red-600" id="receiptTotal">Rp 0</span>
                    </div>
                </div>

                <div class="mt-4 pt-3 border-t border-dashed border-gray-200 text-center text-[11px] text-gray-400">
                    Silakan siapkan pembayaran tunai / QRIS saat pesanan tiba.
                </div>
            </div>
        </div>

        <div class="mt-5 pb-1 space-y-2.5">
            <button onclick="resetApp()" class="w-full bg-gray-900 hover:bg-gray-800 active:scale-95 text-white font-bold text-sm py-3.5 rounded-2xl shadow-md transition-all flex items-center justify-center gap-2">
                <i class="fa-solid fa-rotate-left"></i>
                <span>Buat Pesanan Baru</span>
            </button>

        <a id="waButton" href="#" target="_blank" class="w-full bg-green-600 hover:bg-green-700 active:scale-95 text-white font-bold text-sm py-3.5 rounded-2xl shadow-md transition-all flex items-center justify-center gap-2">
            <i class="fa-brands fa-whatsapp text-lg"></i>
            <span>Kirim Struk ke WhatsApp Penjual</span>
        </a>
        </div>
    </div>

</div>

<script>
    // JavaScript di sini HANYA bertugas mengirim data ke server Python (Flask)
    // Seluruh perhitungan harga, validasi, nomor order, dan link WA dikerjakan oleh Python.
    let orderState = { nama: "", metode: "", alamat: "", jumlahMie: 1, qtyCeker: 0, qtyKerupuk: 0 };

    function goToScreen(num) {
        document.querySelectorAll(".screen").forEach((el) => el.classList.remove("active"));
        document.getElementById("screen-" + num).classList.add("active");
        window.scrollTo({ top: 0, behavior: "smooth" });
    }

    function changeQty(delta) {
        const input = document.getElementById("inputJumlah");
        let nextVal = Math.max(1, Math.min(50, (parseInt(input.value) || 1) + delta));
        input.value = nextVal;
        updateLivePrice();
    }

    async function updateLivePrice() {
        const jumlah = parseInt(document.getElementById("inputJumlah").value) || 1;
        const res = await fetch("/api/hitung-subtotal", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ jumlah_mie: jumlah })
        });
        const data = await res.json();
        document.getElementById("liveSubtotal").innerText = data.subtotal_fmt;
    }

    function toggleAddressField() {
        const metode = document.getElementById("inputMetode").value;
        const box = document.getElementById("addressContainer");
        const input = document.getElementById("inputAlamat");
        if (metode.includes("Pick Up")) {
            box.classList.add("hidden");
            input.required = false;
            input.value = "";
            document.getElementById("addressError").classList.add("hidden");
        } else {
            box.classList.remove("hidden");
            input.required = true;
        }
    }

    async function handleOrderSubmit(e) {
        e.preventDefault();
        orderState = {
            nama: document.getElementById("inputNama").value.trim(),
            metode: document.getElementById("inputMetode").value,
            alamat: document.getElementById("inputAlamat").value.trim(),
            jumlahMie: parseInt(document.getElementById("inputJumlah").value) || 1,
            qtyCeker: 0,
            qtyKerupuk: 0
        };

        const res = await fetch("/api/preview", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(orderState)
        });
        const data = await res.json();

        if (!res.ok) {
            document.getElementById("addressError").classList.remove("hidden");
            document.getElementById("inputAlamat").focus();
            return;
        }

        document.getElementById("addressError").classList.add("hidden");
        renderPreview(data);
        goToScreen(4);
    }

    function renderPreview(data) {
        let html = "";
        data.items.forEach((it, idx) => {
            html += `<div class="flex justify-between">
                <span>${idx + 1}. ${it.nama} (x${it.jumlah})</span>
                <span class="font-bold">${it.total_fmt}</span>
            </div>`;
        });
        html += `<div class="border-t border-orange-200 pt-1.5 mt-1.5 flex justify-between font-extrabold text-red-600">
            <span>Subtotal Sementara</span>
            <span>${data.subtotal_fmt}</span>
        </div>`;
        document.getElementById("cartPreviewBox").innerHTML = html;
    }

    function openToppingPicker() {
        document.getElementById("qtyCeker").innerText = orderState.qtyCeker;
        document.getElementById("qtyKerupuk").innerText = orderState.qtyKerupuk;
        document.getElementById("toppingPickerBox").classList.remove("hidden");
        document.getElementById("toppingChoiceButtons").classList.add("hidden");
    }

    function changeToppingQty(jenis, delta) {
        if (jenis === "ceker") {
            orderState.qtyCeker = Math.max(0, Math.min(20, orderState.qtyCeker + delta));
            document.getElementById("qtyCeker").innerText = orderState.qtyCeker;
        } else {
            orderState.qtyKerupuk = Math.max(0, Math.min(20, orderState.qtyKerupuk + delta));
            document.getElementById("qtyKerupuk").innerText = orderState.qtyKerupuk;
        }
    }

    async function saveToppingOnly() {
        const res = await fetch("/api/preview", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(orderState)
        });
        const data = await res.json();
        renderPreview(data);
        document.getElementById("toppingPickerBox").classList.add("hidden");
        document.getElementById("toppingChoiceButtons").classList.remove("hidden");
    }

    async function finishOrder() {
        const res = await fetch("/api/selesai", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(orderState)
        });
        const data = await res.json();

        document.getElementById("receiptOrderId").innerText = "Order " + data.order_id;
        document.getElementById("receiptDate").innerText = data.waktu;
        document.getElementById("receiptName").innerText = data.nama;
        document.getElementById("receiptMethod").innerText = data.metode;

        if (data.metode.includes("Delivery")) {
            document.getElementById("receiptAddressRow").classList.remove("hidden");
            document.getElementById("receiptAddress").innerText = data.alamat;
        } else {
            document.getElementById("receiptAddressRow").classList.add("hidden");
        }

        let itemsHtml = "";
        data.items.forEach((it) => {
            itemsHtml += `<div class="flex justify-between items-start">
                <div>
                    <p class="font-bold text-gray-800">${it.nama}</p>
                    <p class="text-[11px] sm:text-xs text-gray-400">${it.jumlah} x ${it.harga_fmt}</p>
                </div>
                <span class="font-bold text-gray-800">${it.total_fmt}</span>
            </div>`;
        });
        document.getElementById("receiptItems").innerHTML = itemsHtml;
        document.getElementById("receiptSubtotal").innerText = data.subtotal_fmt;
        document.getElementById("receiptDeliveryFee").innerText = data.ongkir_fmt;
        document.getElementById("receiptTotal").innerText = data.total_fmt;
        document.getElementById("waButton").href = data.url_wa;

        goToScreen(5);
    }

    function resetApp() {
        document.getElementById("orderForm").reset();
        document.getElementById("inputJumlah").value = 1;
        orderState = { nama: "", metode: "", alamat: "", jumlahMie: 1, qtyCeker: 0, qtyKerupuk: 0 };
        document.getElementById("toppingPickerBox").classList.add("hidden");
        document.getElementById("toppingChoiceButtons").classList.remove("hidden");
        document.getElementById("addressError").classList.add("hidden");
        toggleAddressField();
        updateLivePrice();
        goToScreen(1);
    }
</script>
</body>
</html>
"""


def hitung_pesanan(data: dict) -> dict:
    """Fungsi inti Python untuk menghitung daftar item, subtotal, ongkir, dan total."""
    jumlah_mie = max(1, int(data.get("jumlahMie", 1)))
    qty_ceker = max(0, int(data.get("qtyCeker", 0)))
    qty_kerupuk = max(0, int(data.get("qtyKerupuk", 0)))
    metode = data.get("metode", "Delivery (Antar Kurir)")

    items = []
    subtotal = 0

    total_mie = HARGA_MIE_AYAM * jumlah_mie
    subtotal += total_mie
    items.append({
        "nama": "Mie Ayam",
        "jumlah": jumlah_mie,
        "harga_fmt": format_rupiah(HARGA_MIE_AYAM),
        "total_fmt": format_rupiah(total_mie),
    })

    if qty_ceker > 0:
        total_ceker = HARGA_CEKER * qty_ceker
        subtotal += total_ceker
        items.append({
            "nama": "Topping Ceker",
            "jumlah": qty_ceker,
            "harga_fmt": format_rupiah(HARGA_CEKER),
            "total_fmt": format_rupiah(total_ceker),
        })

    if qty_kerupuk > 0:
        total_kerupuk = HARGA_KERUPUK * qty_kerupuk
        subtotal += total_kerupuk
        items.append({
            "nama": "Topping Kerupuk",
            "jumlah": qty_kerupuk,
            "harga_fmt": format_rupiah(HARGA_KERUPUK),
            "total_fmt": format_rupiah(total_kerupuk),
        })

    ongkir = BIAYA_ONGKIR_DELIVERY if "Delivery" in metode else 0
    grand_total = subtotal + ongkir

    return {
        "items": items,
        "subtotal": subtotal,
        "subtotal_fmt": format_rupiah(subtotal),
        "ongkir_fmt": format_rupiah(ongkir),
        "total_fmt": format_rupiah(grand_total),
    }


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route("/api/hitung-subtotal", methods=["POST"])
def api_hitung_subtotal():
    data = request.get_json() or {}
    jumlah_mie = max(1, int(data.get("jumlah_mie", 1)))
    subtotal = HARGA_MIE_AYAM * jumlah_mie
    return jsonify({"subtotal_fmt": format_rupiah(subtotal)})


@app.route("/api/preview", methods=["POST"])
def api_preview():
    data = request.get_json() or {}
    metode = data.get("metode", "")
    alamat = data.get("alamat", "").strip()

    if "Delivery" in metode and not alamat:
        return jsonify({"error": "Alamat wajib diisi untuk metode Delivery"}), 400

    hasil = hitung_pesanan(data)
    return jsonify(hasil)


@app.route("/api/selesai", methods=["POST"])
def api_selesai():
    global order_counter
    data = request.get_json() or {}
    nama = data.get("nama", "").strip()
    metode = data.get("metode", "Delivery (Antar Kurir)")
    alamat = data.get("alamat", "").strip() or "-"

    hasil = hitung_pesanan(data)
    order_id = f"#MIE-{order_counter:03d}"
    waktu = datetime.now().strftime("%d %b %Y, %H:%M")
    order_counter += 1

    rincian_teks = "\n".join(
        f"{i + 1}. {it['nama']} ({it['jumlah']}x) = {it['total_fmt']}"
        for i, it in enumerate(hasil["items"])
    )
    baris_alamat = f"*Alamat:* {alamat}\n" if "Delivery" in metode else ""
    pesan_wa = (
        f"Halo Penjual Mie Ayamku! Saya ingin konfirmasi pesanan baru:\n\n"
        f"*No. Order:* {order_id}\n"
        f"*Waktu:* {waktu}\n"
        f"*Nama:* {nama}\n"
        f"*Metode:* {metode}\n"
        f"{baris_alamat}\n"
        f"*Rincian Pesanan:*\n{rincian_teks}\n\n"
        f"*Subtotal:* {hasil['subtotal_fmt']}\n"
        f"*Ongkir:* {hasil['ongkir_fmt']}\n"
        f"*Total Bayar:* *{hasil['total_fmt']}*\n\n"
        f"Terima kasih!"
    )
    url_wa = f"https://wa.me/{NOMOR_PENJUAL}?text={quote(pesan_wa)}"

    return jsonify({
        "order_id": order_id,
        "waktu": waktu,
        "nama": nama,
        "metode": metode,
        "alamat": alamat,
        "items": hasil["items"],
        "subtotal_fmt": hasil["subtotal_fmt"],
        "ongkir_fmt": hasil["ongkir_fmt"],
        "total_fmt": hasil["total_fmt"],
        "url_wa": url_wa,
    })


if __name__ == "__main__":
    app.run(debug=True)