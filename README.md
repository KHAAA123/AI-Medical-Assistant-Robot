# AI Medical Assistant Robot for Hospitals

The voice and touch assistant of a hospital medicine-delivery robot, running on an **NVIDIA Jetson Nano**. Patients and staff ask questions by voice or on the touch screen. Answers come from hospital data through **retrieval-augmented generation (RAG)**, and authorized staff can dispense medicine from Arduino-controlled trays.

This repository is part of the Autonomous Hospital Delivery Robot project. The navigation stack is in [Hospital-delivery-robot](https://github.com/KHAAA123/Hospital-delivery-robot).

**Status:** academic prototype. It has not been used in a working hospital, and it does not give medical advice.

## Features

- **Voice conversation** in Vietnamese and English with the Gemini Live API. The browser gets a short-lived token, so the API key stays on the server.
- **Hybrid RAG engine** over hospital records: doctors, schedules, departments, service packages, FAQs and policies.
  - Exact and alias matching, local BM25 and reciprocal rank fusion.
  - Optional dense retrieval with an ONNX embedding model on the Jetson Nano. Without it, the engine uses lexical search only.
  - Safety gates: no diagnosis or prescriptions, and the RAG engine never triggers the medicine trays.
- **Medicine dispensing**: upload orders from Excel, look up a patient's order, and open the right tray and door through the Arduino.
- **Pharmacity product search** with short answers about each product.
- **Touch-first kiosk UI** with QR scanning and a doctor area.
- **65 unit tests** for order validation, configuration, Arduino control, dispensing, RAG and login.

## Architecture

```text
            Patient / staff
                  │  voice · touch · QR
                  ▼
     Kiosk web UI (HTML / CSS / JS)
                  │  HTTP (localhost)
                  ▼
      Python backend (server.py) ─────────────► Gemini Live API
       │            │            │                (ephemeral token)
       ▼            ▼            ▼
   RAG engine   Pharmacity   Medicine dispensing
  (lexical +    module        workflow
   ONNX dense)                   │ serial
                                 ▼
                    Arduino: trays and doors
```

## Project structure

```text
├── server.py               # Backend: web UI, /robot/api/* endpoints, dispensing workflow, Arduino manager
├── test_server_safety.py   # Backend tests
├── RAG/                    # RAG engine, dense retrieval, fictional sample dataset, tests
├── pharmacity_chatbot/     # Pharmacity product search and Q&A, tests
├── kiosk_ui/               # Kiosk web UI
├── Arduino/                # Firmware for trays (Khay), doors (Cua) and both (Cua_Khay), wiring guide
├── docs/
│   ├── SETUP.md            # Detailed Jetson setup guide
│   ├── PROJECT_GOALS.md    # Requirements and acceptance criteria (Vietnamese)
│   └── STYLE_GUIDE.md      # UI style guide
├── requirements.txt
└── .env.example
```

## Technologies

| Category | Technologies |
|---|---|
| Languages | Python, JavaScript, Arduino C++ |
| LLM | Gemini API, Gemini Live (voice) |
| Retrieval | BM25, reciprocal rank fusion, ONNX Runtime embeddings |
| Backend | Python standard-library HTTP server |
| Frontend | HTML, CSS, JavaScript |
| Hardware | NVIDIA Jetson Nano, Arduino |
| Data | openpyxl (Excel orders), pyserial |

## Installation

```bash
git clone https://github.com/KHAAA123/AI-Medical-Assistant-Robot.git
cd AI-Medical-Assistant-Robot
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env     # then set GEMINI_API_KEY, DOCTOR_PASSWORD and ARDUINO_PORT
python server.py         # open http://127.0.0.1:8000
```

Run the tests:

```bash
python -m unittest test_server_safety RAG.test_rag_engine pharmacity_chatbot.tests.test_pharmacity_service
```

See [docs/SETUP.md](docs/SETUP.md) for the full Jetson setup, including serial-port permissions, your own hospital data and the optional dense-retrieval model.

## Security notes

- API keys and the doctor password are read from `.env` on the server and are never sent to the browser.
- The doctor login is checked by the backend (`/robot/api/doctor/login`).
- The robot-control endpoints do not have their own authentication yet, so the app is bound to `127.0.0.1` by default and should only run on the kiosk itself or a closed network.

## Data

- `RAG/sample_hospital.jsonl` is a small fictional dataset. The hospital, doctors, prices and phone number are invented. To use other data, see [Hospital data](docs/SETUP.md#hospital-data).
- During development, the prototype used public information from a hospital website. The sample replaces it.
- Pharmacity product data is fetched from the public pharmacity.vn website at query time. This project is not affiliated with Pharmacity.

## Future work

- ROS 2 integration with the navigation stack
- Server-side authentication for all robot-control endpoints
- Hospital Information System (HIS) and electronic medical record (EMR) integration
- Face recognition for patient check-in

## Team

Developed as part of the hospital delivery robot project at DC Lab, University of Economics Ho Chi Minh City (UEH).

## License

Released under the [MIT License](LICENSE). Bundled third-party files, such as `kiosk_ui/vendor/jsQR.js`, keep their own licenses.
