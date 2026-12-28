# Setup on the Jetson

The app is a Python backend with a static web UI. It answers questions from a hospital dataset (RAG), looks up Pharmacity products, talks through Gemini Live, and controls the medicine trays and doors through an Arduino.

## Main parts

- `server.py`: main backend. Serves the UI and the `/robot/api/*` endpoints.
- `kiosk_ui/`: touch-first kiosk web UI.
- `RAG/`: search engine over the hospital dataset.
- `pharmacity_chatbot/`: finds and summarizes Pharmacity product information.
- `Arduino/`: firmware and wiring guide for the trays and doors.

## Installation

Python 3.10 or newer is required. Check the version on the Jetson first:

```bash
python3 --version
```

Clone the repository and install the dependencies:

```bash
git clone https://github.com/KHAAA123/AI-Medical-Assistant-Robot.git
cd AI-Medical-Assistant-Robot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create the local configuration file:

```bash
cp .env.example .env
nano .env
```

Values to set in `.env`:

- `GEMINI_API_KEY`: Gemini API key.
- `DOCTOR_USERNAME`, `DOCTOR_PASSWORD`: login for the doctor area. `DOCTOR_PASSWORD` is required.
- `HOSPITAL_DATA_PATH`: hospital dataset. Leave it empty to use the fictional sample (see [Hospital data](#hospital-data)).
- `ROBOT_APP_HOST`: `127.0.0.1` by default, for the kiosk. Do not use `0.0.0.0` while the robot-control endpoints have no server-side authentication.
- `ROBOT_APP_PORT`: `8000` by default.
- `ARDUINO_PORT`: usually `/dev/ttyACM0` or `/dev/ttyUSB0` on the Jetson.

If the Jetson user cannot open the serial port, add it to the `dialout` group, then log out and back in:

```bash
sudo usermod -aG dialout "$USER"
```

Start the app:

```bash
python server.py
```

Open `http://127.0.0.1:8000` in the browser on the Jetson. With the default host, other machines cannot reach the app.

## Hospital data

The repository ships with `RAG/sample_hospital.jsonl`: 32 fictional records about one invented hospital. To use other data:

1. Save a JSONL file with the same fields in `data/`, for example `data/hospital.jsonl`. Git ignores this folder.
2. Set `HOSPITAL_DATA_PATH=data/hospital.jsonl` in `.env`.
3. Restart the server. The start-up log prints the hospital name, the number of records and the file in use.

The first `hospital_info` record must have a `canonical_name` and a `hotline`. The assistant takes the hospital name and the hotline from it.

## Optional dense retrieval

The RAG engine works without extra packages. Dense retrieval needs an ONNX embedding model and three more packages:

```bash
pip install numpy onnxruntime tokenizers
python -m RAG.build_embeddings --jsonl data/hospital.jsonl --model-dir <folder with model.onnx and tokenizer.json>
```

On the Jetson Nano, use NVIDIA's ONNX Runtime wheel.

The command writes `embeddings.npy` and `dense_meta.json` next to the dataset, where the engine looks for them. Run it again whenever the dataset changes. The docstring of `RAG/build_embeddings.py` shows how to export a small multilingual model to ONNX.

## Checks

Run the tests after installing the dependencies:

```bash
python -m unittest test_server_safety RAG.test_rag_engine pharmacity_chatbot.tests.test_pharmacity_service
```

Ask the RAG engine one question about the sample hospital:

```bash
python -m RAG.rag_engine "Bệnh viện Demo ở đâu?" --json
```

## Runtime data

The app creates `data/` when it needs it. Uploaded orders, Arduino settings and the generated Excel template stay there and are never committed, so sensitive data does not reach GitHub.

`.env` is not committed either. Use `.env.example` as the template for a new machine.
