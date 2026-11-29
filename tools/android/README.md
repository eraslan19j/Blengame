# Android test imzasi

`debug.keystore` herkese acik bir **test anahtaridir**; parolasi `android`,
takma adi `androiddebugkey`. Her CI derlemesinde ayni anahtar kullanilir,
boylece test APK'lari birbirinin uzerine kurulabilir. Bu anahtara guvenilmez:
herkes bununla APK imzalayabilir. Play Store veya uretim surumleri icin gizli,
korunmus ve ayri bir yayin anahtari gerekir.
