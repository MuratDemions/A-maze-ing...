# A-Maze-ing Proje Anlatımı

## Proje Amacı

A-Maze-ing, bir yapılandırma dosyasından okunan ayarlara göre rastgele bir labirent oluşturan bir Python projesidir. Amaç, hem "perfect" hem de oyun için kullanılabilir bir labirent üretebilmek ve çıktı formatını 42 eğitim konusuna uygun olarak saklamaktır.

## Ne yapıyor?

* `a_maze_ing.py` ana programı: `config.txt` veya başka bir yapılandırma dosyası ile çalışır.
* `mazegen.py` yeniden kullanılabilir modül: `MazeGenerator` sınıfı ile labirent üretir.
* Üretilen labirent, her hücreyi tek bir onaltılı karakterle kodlayarak bir çıkış dosyasına yazılır.
* Çıktı dosyasında ayrıca giriş/çıkış koordinatları ve en kısa yol N/E/S/W harfleriyle bulunur.
* Terminalde labirenti görselleştirme desteği içerir.

## Nasıl çalışır?

1. `config.txt` içinden parametreler okunur.
2. `MazeGenerator` labirenti oluşturur.
3. Eğer `PERFECT=False` ise ek döngüler açılarak oynanabilirlik artırılır.
4. `maze.txt` aynı formata uygun olarak yazılır.
5. Program, üretim sonrası kısa yol ve desen bilgilerini ekranda gösterir.

## Dikkat edilen noktalar

* Labirent hücreleri arasında çıkan duvar kodlaması tutarsız olmaz.
* Giriş ve çıkış sınırlar içinde ve farklıdır.
* 42 deseni mümkünse labirentin içinde görünür şekilde konumlandırılır.
* Küçük boyutlarda 42 deseni yapılmaz, fakat işlem devam eder.
* `PERFECT=True` tek yol garantisi sağlayan mükemmel labirent üretir.
* `PERFECT=False` modunda en az iki bağımsız rota mevcut olmaya çalışılır.

## Kullanılan dosyalar

* `a_maze_ing.py`: Programın ana çalışma dosyası.
* `mazegen.py`: Labirent üretimi ve veri modelini tutan modül.
* `config.txt`: Örnek ayar dosyası.
* `requirements.txt`: bağımlılıklar.
* `README.md`: proje açıklaması ve kullanım bilgisi.
* `Makefile`: yükleme, çalıştırma, lint ve temizleme komutları.

## Kullanım

```bash
make install
make run
```

## Neler geliştirilebilir?

* Terminal renderinde duyarlı yeniden boyutlandırma.
* `maze_analyzer.py` ile otomatik doğrulama entegrasyonu.
* Birden fazla algoritma seçeneği sunma.
* Görsel (MLX veya GUI) render ekleme.
