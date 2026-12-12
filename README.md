# Two Paths (@Two_PathsStories)

قناة يوتيوب Shorts بالستيك مان. الريلز بتتعمل **كلها بالكود**: Python + Pillow + numpy، والحركة حقيقية من
**CMU motion capture**، والفيديو بيتجمع بـ ffmpeg. مفيش برنامج مونتاج ولا فيديو AI. كل ريل ملف Python واحد في `stick/`.

> الشغل كله على الفرع **`claude/two-paths`** (مش `main`).

## 1. نسخ المشروع
```bash
git clone --single-branch -b claude/two-paths https://github.com/yousefgomaa-ai/fl-reels.git two-paths
cd two-paths
```
- المشروع حجمه كبير (حوالي 2 جيجا) عشان الفيديوهات الجاهزة (`*.mp4`) متسجلة جواه.
- لو عايز الكود من غير الفيديوهات القديمة:
  `git clone --single-branch -b claude/two-paths --filter=blob:limit=5m <نفس اللينك>`.
  الفيديوهات بتتنزل بعد كده لما تفتحها.

## 2. التجهيز (مرة واحدة)
1. **Python 3.11+** والمكتبات: `pip install -r requirements.txt`
2. **ffmpeg** يكون متسطب وشغال من أي مكان: https://ffmpeg.org/download.html
3. **الخطوط:**
   - Inter (https://rsms.me/inter/).
   - Liberation Serif Bold.
   - غيّر مسار `FD` في `stick/perfect_wave.py` لفولدر الخطوط عندك.
4. **الحركات (CMU mocap):**
   ```bash
   git clone --filter=blob:none --no-checkout https://github.com/una-dinosauria/cmu-mocap
   cd cmu-mocap && git sparse-checkout set --no-cone cmu-mocap-index-text.txt && git checkout
   git checkout HEAD -- data/009/09_01.bvh        # كل حركة لوحدها (الأرقام في stick/LESSONS.md)
   ```
   وبعدها: `export CMU_BVH=<المسار>/cmu-mocap/data`
5. **الموسيقى:**
   - Kevin MacLeod من https://incompetech.com (رخصة CC BY 4.0).
   - حطها في `study/music/`، والأسماء المستخدمة في `study/music/fetched.json`.
6. **اختياري، لتجربة Blender:**
   - `pip install bpy`
   - على Linux كمان: `apt-get install libegl1 libegl-mesa0 libgl1-mesa-dri`

## 3. تشغيل ريل
```bash
python3 stick/growth.py --stills                 # صور سريعة -> stick/growth/stills.png
python3 stick/growth.py stick/growth.mp4         # الفيديو الكامل بالصوت
ffmpeg -i stick/growth.mp4 -an -c:v copy stick/growth-nosound.mp4   # نسخة صامتة
```

## 4. اقرأ بالترتيب ده
| الملف | فيه إيه |
|---|---|
| `CLAUDE.md` | **ابدأ هنا:** "دستور" القناة، اللي عجب واللي اترفض، ملفات المحرك، أرقام الحركات |
| `stick/LESSONS.md` | **كل الحركات اللي نجحت واللي فشلت، التجارب، كل الأخطاء وإصلاحها** |
| `stick/WORKFLOW.md` | قواعد صاحب القناة وأرقام القناة |
| `stick/PRODUCTION.md` | خطوات إنتاج ريل من الفكرة للرفع |
| `stick/HANDOFF.md` | ملاحظات كل ريل اتعمل (بالتاريخ) |
| `stick/IDEAS.md`, `stick/SYMBOLIC.md`, `stick/TOURNAMENT.md` | أفكار جاية |

## 5. أهم الملفات
- **المحرك:**
  - `stick/mocap.py`: قراءة ملفات BVH.
  - `stick/orbit3d.py`: الوضعيات 3D والكاميرا.
  - `stick/compare.py`: رسم الشخصية.
  - `stick/money_chars.py`: الوشوش.
  - `stick/perfect_wave.py`: النصوص والمؤثرات الصوتية.
  - `stick/brand.py`: اسم القناة فوق.
- **أحسن الريلز (اتعلم منها):**
  - `stick/track.py`: السباق، أحسن فيديو.
  - `stick/box3d.py`: حلبة 3D.
  - `stick/obstacle.py`: مسار العقبات.
  - `stick/growth.py`: Growth Hurts، فيه آخر تحسينات الشكل.
  - `stick/temple.py`: الهروب من المعبد.
- **قالب ريل جديد:** `stick/reel_template.py`، ومعاه `stick/versus.py` لريلز "مين يكسب".
- **تجربة Blender:** `stick/blender_test.py`. نفس الحركات بإضاءة 3D حقيقية (Cycles)، والصور في `stick/blender_test/`.

## 6. الأدوات للمستوى الأعلى (Blender)
- **البرامج:**
  - Blender: https://www.blender.org/download/
  - دليل Blender: https://docs.blender.org/manual/en/latest/
  - Mixamo (حركات جاهزة): https://www.mixamo.com
  - Cascadeur: https://cascadeur.com
  - DaVinci Resolve: https://www.blackmagicdesign.com/products/davinciresolve
  - CapCut: https://www.capcut.com
- **المؤثرات الصوتية:**
  - https://pixabay.com/sound-effects/
  - https://freesound.org
- **دليل تحليل القناة المرجعية (Simply Animated Visuals):** https://claude.ai/artifact/4cfv9DqqmVxn69ws3Rmksb
- **مهم:** Eevee محتاج كارت شاشة، ويُفضّل NVIDIA RTX.

## 7. الكريدت في وصف كل فيديو
```
Music: "<track>" by Kevin MacLeod (incompetech.com), Licensed under CC BY 4.0
Motion data: CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu)
```
