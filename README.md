# integrasi-elevenlabs

Voiceover bahasa Indonesia untuk konten geologi emas KTDN, dibuat dengan ElevenLabs.

## Isi

| Folder | Isi |
|---|---|
| `video/` | Reel siap upload (MP4 9:16) dan cover |
| `audio/` | Hasil akhir VO (MP3) |
| `tools/` | Skrip render Reel (`build_reel.py`, `build_reel_sumbar.py`), peta (`make_maps.py`), timing VO (`words_align.py`), subtitle, logo; gambar Reel Sumbar di `tools/sumbar/` |
| `naskah/` | Naskah tiap VO, suara dan model yang dipakai, serta fakta yang perlu dicek |

## Daftar Reel

| Judul | Durasi | Suara | Video | Paket konten |
|---|---|---|---|---|
| 3 Petunjuk Emas Sumatra Barat | 75 detik | Aldi | [MP4](video/Reel_Sumbar_3Petunjuk_Aldi_75s.mp4) · [cover](video/Reel_Sumbar_cover.jpg) | [naskah, judul, deskripsi, hashtag](naskah/reel-sumbar-3-petunjuk.md) |
| Batu Merah Berkarat, 3 Tanda Penunjuk Emas (gossan) | 59 detik | Aldi | [MP4](video/Reel_Gossan_3Tanda_Aldi_59s.mp4) · [cover](video/Reel_Gossan_cover.jpg) | [naskah, judul, deskripsi, hashtag](naskah/reel-gossan-3-tanda.md) |

## Daftar VO

| Judul | Durasi | Suara | Audio | Naskah |
|---|---|---|---|---|
| 3 Petunjuk Emas Sumatra Barat (untuk Reel) | 71 detik | Aldi | [MP3](audio/VO_Sumbar_3Petunjuk_Aldi_71s.mp3) | [naskah](naskah/reel-sumbar-3-petunjuk.md) |
| Emas Bukit Barisan, Sumatra Barat | 75 detik | Aldi | [MP3](audio/VO_BukitBarisan_Sumbar_Aldi_75s.mp3) | [naskah](naskah/bukit-barisan-sumbar.md) |
| Emas Pasaman, Sumatra Barat | 70 detik | Aldi | [MP3](audio/VO_Pasaman_Aldi_70s.mp3) | [naskah](naskah/pasaman.md) |
| Sabuk Emas Mother Lode, California (versi awal) | 80 detik | Jarwo | — | [naskah](naskah/mother-lode-california.md) |

## Catatan

Kunci API ElevenLabs tidak disimpan di repo ini. VO dibuat lewat connector ElevenLabs di Claude.
