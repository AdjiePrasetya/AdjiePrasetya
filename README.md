<a href="https://github.com/AdjiePrasetya/doc-enhance-ocr">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/hero-light.svg">
    <img src="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/hero-dark.svg" width="100%" alt="Adjie Prasetya. The name starts out tilted, shadowed and noisy, then a seven stage pipeline cleans it and levels it at zero degrees.">
  </picture>
</a>

Informatics student at Universitas Tanjungpura in Pontianak, Indonesia. I work on computer vision and applied machine learning, and I build the services and interfaces around them.

[LinkedIn](https://linkedin.com/in/ajiii) · [X](https://x.com/__kn0wn__) · [Instagram](https://instagram.com/jiprsty4) · [Email](mailto:adjie0915@gmail.com)

<sub>The banner is real output. I gave my name a shadow, blur, sensor noise and a 5.5° tilt, then ran it through the seven stages of <a href="https://github.com/AdjiePrasetya/doc-enhance-ocr">doc-enhance-ocr</a>. The last stage measured the tilt and removed it.</sub>

## Selected work

### [Document clean-up for OCR](https://github.com/AdjiePrasetya/doc-enhance-ocr)

Phone photos of paper come out dim, noisy and crooked. This pipeline repairs them before Tesseract reads them. Across six test photos, the mean character error rate fell from 68.0% to 27.8%. The photo with glare got worse, and the chart shows that too.

<a href="https://github.com/AdjiePrasetya/doc-enhance-ocr">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/ocr-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/ocr-light.svg">
    <img src="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/ocr-dark.svg" width="100%" alt="Character error rate before and after clean-up for six photos. Five improve, the one with glare gets worse. The mean falls from 68.0% to 27.8%.">
  </picture>
</a>

<sub>Python, OpenCV, scikit-image, Tesseract, Streamlit. Team course project.</sub>

### [TanjakSyn](https://github.com/AdjiePrasetya/TanjakSyn)

Virtual try-on for the tanjak, the folded cloth headdress worn by Malay men. MediaPipe finds the face, and three landmarks set the size, angle and position of the cloth. The catalogue explains where each style comes from and puts buyers in touch with the people who make them.

<a href="https://github.com/AdjiePrasetya/TanjakSyn">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/tanjak-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/tanjak-light.svg">
    <img src="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/tanjak-dark.svg" width="100%" alt="Three faces drawn as landmark points. A Bugis, a Pontianak and a Sambas tanjak settle on them and follow as the heads tilt.">
  </picture>
</a>

<sub>Python, Flask, MediaPipe, OpenCV, SQLite. Cloth traced from the app's own images; the faces are schematic.</sub>

### [Smart Door Lock](https://github.com/AdjiePrasetya/Smart-Door-Lock)

Access control and live monitoring for campus server rooms and labs. MQTT may deliver the same fingerprint event twice, so the Go service keys every event by `event_id` and drops the copy. A database trigger refuses edits and deletes on the access log.

<a href="https://github.com/AdjiePrasetya/Smart-Door-Lock">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/lock-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/lock-light.svg">
    <img src="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/lock-dark.svg" width="100%" alt="An event travels from an ESP32 through Mosquitto to a Go service, then to the access log and a React dashboard. A repeated event is dropped.">
  </picture>
</a>

<sub>Go, PostgreSQL, Mosquitto, WebSocket, TypeScript, React, Docker.</sub>

### [SIPBMN-FT](https://github.com/AdjiePrasetya/SIPBMN-FT-UNTAN)

Room and equipment loans for the Faculty of Engineering, covering 17 rooms. Every request is checked for overlaps inside a database transaction before it is saved.

<a href="https://github.com/AdjiePrasetya/SIPBMN-FT-UNTAN">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/booking-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/booking-light.svg">
    <img src="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/booking-dark.svg" width="100%" alt="A timetable for three rooms. A request that overlaps an existing booking is refused, and the same request at a free hour is accepted.">
  </picture>
</a>

<sub>PHP 8, MySQL. Room names are real; the bookings shown are examples.</sub>

### [Water Sort](https://adjieprasetya.github.io/)

A browser puzzle that can solve itself. Breadth-first search finds the shortest answer, and depth-first search settles for the first one it reaches. The solution below came out of the solver. [Play it](https://adjieprasetya.github.io/) or [read the code](https://github.com/AdjiePrasetya/AdjiePrasetya.github.io).

<a href="https://adjieprasetya.github.io/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/water-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/water-light.svg">
    <img src="https://raw.githubusercontent.com/AdjiePrasetya/AdjiePrasetya/main/Assets/profile/water-dark.svg" width="100%" alt="Five tubes holding three liquids are sorted in seven pours, found by breadth-first search after 538 states.">
  </picture>
</a>

<sub>JavaScript, HTML and CSS, no dependencies.</sub>

## In progress

**Road damage detection.** Pothole detection that feeds a Surface Distress Index estimate for PKRMS road surveys. The [repo](https://github.com/AdjiePrasetya/PKRMS---SDI-Method) holds the GPU-ready FastAPI container so far; the model comes next.

**AI meeting assistant.** Speaker diarization and task extraction from recordings. Not public yet.

## Machine learning notebooks

| Notebook | Result |
| :--- | :--- |
| [Diabetes prediction](https://github.com/AdjiePrasetya/Diabetes-Model-Prediction-with-Ensemble-Models-and-Imbalance-Handling-Techniques), 100,000 records | Undersampling lifted random forest macro recall from 0.84 to 0.91 and cost it macro F1, 0.90 to 0.77 |
| [Intrusion detection](https://github.com/AdjiePrasetya/Cybersecurity-Intrusion-Detection-Using-Ensemble-Methods), 9,537 sessions | Tuned random forest reached 0.89 accuracy and 0.88 macro F1 |
| [Flight delays](https://github.com/AdjiePrasetya/Kaggle-Competition-mlcourse.ai-Flight-delays), Kaggle | Best submission scored 0.709 ROC AUC |
| [Innovative AI Challenge 2024](https://github.com/AdjiePrasetya/Competitive-Machine-Learning-on-Kaggle-with-Regression-model-by-Innovative-AI-Challenge-2024), Kaggle | 62nd place, my first competition |

[All repositories](https://github.com/AdjiePrasetya?tab=repositories)

## Tools

| | Used in the repos on this page |
| :--- | :--- |
| Vision | OpenCV, scikit-image, MediaPipe, Tesseract |
| Machine learning | scikit-learn, XGBoost, LightGBM, imbalanced-learn, pandas, NumPy |
| Backend | Go, Python (Flask, FastAPI), PHP, PostgreSQL, MySQL, SQLite, MQTT, WebSocket |
| Frontend | TypeScript, React, JavaScript, Streamlit |
| Delivery | Docker, Nginx, systemd |

Also in my toolkit, not yet behind a public project: PyTorch, TensorFlow, Hugging Face, MLflow, Airflow, Kafka, RabbitMQ, Redis, Spring, C++ and Rust. For security work: Kali, Wireshark, Burp Suite, Nmap, sqlmap and Metasploit.

---

Open to collaboration, open-source work and freelance projects. Write to [adjie0915@gmail.com](mailto:adjie0915@gmail.com).
