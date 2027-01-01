# esp-pincheck

ESP32 ve Arduino projeleri için komut satırı (CLI) tabanlı pinout ve devre doğrulayıcı. Kodu karta yüklemeden önce hatalı pin kullanımlarını yakalar.

## Ne İşe Yarar?
`.ino` veya `.cpp` dosyanı tarar ve seçtiğin kartın kurallarına göre şu hataları raporlar:
* **FLASH_CONFLICT (ERROR):** SPI Flash için ayrılmış pinlerin kullanılması (örn. GPIO 6–11).
* **INPUT_ONLY_OUTPUT (ERROR):** Sadece giriş (input-only) destekleyen pinlere `OUTPUT` veya `digitalWrite` yapılması (örn. GPIO 34–39).
* **INPUT_ONLY_NO_PULL (ERROR):** Dahili pull-up/pull-down direnci olmayan pinlerde `INPUT_PULLUP` kullanılması.
* **DUPLICATE_PIN (WARN):** Aynı pinin birden fazla farklı isimle tanımlanması.
* **STRAPPING_PIN (WARN):** Boot (açılış) modunu etkileyen pinlerin kullanılması (örn. GPIO 0, 2, 12, 15).
* **PSRAM_CONFLICT (WARN):** PSRAM ile çakışabilecek pinlerin kullanılması (örn. GPIO 16, 17).

## Kurulum

```bash
git clone [https://github.com/S3ng-53/esp-pincheck.git](https://github.com/KULLANICI_ADIN/esp-pincheck.git)
cd esp-pincheck
python -m venv .venv
source .venv/bin/activate.fish  # bash için: source .venv/bin/activate
pip install -r requirements.txt
```

## Kullanım

Kontrol etmek istediğin Arduino dosyasını ve kart modelini parametre olarak ver:

```bash
python cli.py test.ino --board esp32_devkit_v1
```

