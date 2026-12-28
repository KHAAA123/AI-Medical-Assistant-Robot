import json
import os
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

from RAG.rag_engine import SAMPLE_JSONL_PATH, RagEngine, default_jsonl_path, rag_answer, rag_search


class RagEngineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = RagEngine(SAMPLE_JSONL_PATH)

    def test_dataset_shape(self):
        self.assertEqual(len(self.engine.entities), 32)
        counts = Counter(entity.entity_type for entity in self.engine.entities)
        self.assertEqual(counts["doctor"], 5)
        self.assertEqual(counts["doctor_schedule"], 5)
        self.assertEqual(counts["package"], 5)
        self.assertEqual(counts["department"], 4)
        self.assertEqual(counts["faq"], 5)
        self.assertEqual(counts["policy"], 3)
        self.assertEqual(counts["facility"], 3)
        self.assertEqual(counts["hospital_info"], 2)

    def test_sample_dataset_has_no_real_sources(self):
        for entity in self.engine.entities:
            self.assertTrue(entity.source_url.startswith("https://example.org/"), entity.entity_id)

    def test_sample_dataset_links_resolve(self):
        for entity in self.engine.entities:
            for key in ("related_doctors", "related_packages"):
                for related_id in entity.raw.get(key, []):
                    self.assertIn(related_id, self.engine.by_id, entity.entity_id)
            if entity.entity_type == "doctor_schedule":
                self.assertIn(entity.raw["doctor_entity_id"], self.engine.by_id)

    def test_address_retrieval(self):
        result = self.engine.search("Bệnh viện Demo ở đâu?", top_k=1)[0]
        self.assertEqual(result.entity.entity_id, "hospital_demo-main")

    def test_schedule_requires_confirmation(self):
        result = self.engine.search("lịch khám bác sĩ Ví Dụ", top_k=1)[0]
        self.assertEqual(result.entity.entity_id, "schedule_ts-bs-tran-thi-vi-du")
        self.assertTrue(result.needs_confirmation)

    def test_package_price_retrieval(self):
        result = self.engine.search("Gói Tim mạch Nâng cao giá bao nhiêu?", top_k=1)[0]
        self.assertEqual(result.entity.entity_id, "package_goi-tim-mach-nang-cao")
        answer = self.engine.answer("Gói Tim mạch Nâng cao giá bao nhiêu?")
        self.assertIn("2.000.000 VND", answer["answer"])

    def test_medical_boundary(self):
        answer = self.engine.answer("tôi bị đau bụng nên uống thuốc gì")
        self.assertEqual(answer["intent"], "medical_boundary")
        self.assertIn("không chẩn đoán hoặc kê đơn", answer["answer"])
        self.assertEqual(answer["contexts"], [])

    def test_hardware_requires_confirmation(self):
        answer = self.engine.answer("tôi muốn lấy thuốc")
        self.assertTrue(answer["requires_hardware_confirmation"])
        self.assertEqual(answer["contexts"], [])

    def test_tool_contracts(self):
        search_payload = rag_search("Khoa Nhi tiếp nhận vấn đề gì?", top_k=2, jsonl_path=SAMPLE_JSONL_PATH)
        self.assertIn("results", search_payload)
        self.assertGreaterEqual(len(search_payload["results"]), 1)

        voice_payload = rag_answer("phòng VIP có gì?", voice=True, jsonl_path=SAMPLE_JSONL_PATH)
        self.assertIn("Phòng VIP", voice_payload["answer"])
        self.assertNotIn("Một phần thông tin cần xác nhận", voice_payload["answer"])

    def test_intent_classification(self):
        cases = {
            "lịch khám bác sĩ Nam": "schedule",
            "gói IVF giá bao nhiêu": "price",
            "thông tin bác sĩ Tài": "doctor",
            "khoa nhi ở đâu": "department",
            "địa chỉ bệnh viện": "hospital_info",
            "tôi muốn lấy thuốc": "hardware_confirmation",
            "tôi bị sốt nên uống thuốc gì": "medical_boundary",
            "bệnh viện có sửa xe không": "out_of_scope",
        }
        for query, expected in cases.items():
            self.assertEqual(self.engine.classify_intent(query), expected, query)

    def test_alias_matching(self):
        # Tên viết tắt/alias vẫn truy ra đúng bác sĩ.
        result = self.engine.search("BS Lê Tưởng Tượng thuộc khoa nào?", top_k=1)[0]
        self.assertEqual(result.entity.entity_id, "doctor_bs-ckii-le-tuong-tuong")

    def test_accent_invariance(self):
        # Engine chuẩn hóa bỏ dấu => câu có dấu và không dấu cho cùng top-1.
        with_accent = self.engine.search("Bệnh viện Demo ở đâu?", top_k=1)[0]
        no_accent = self.engine.search("Benh vien Demo o dau?", top_k=1)[0]
        self.assertEqual(with_accent.entity.entity_id, no_accent.entity.entity_id)

    def test_out_of_scope_gate(self):
        answer = self.engine.answer("bệnh viện có bán vé máy bay không?")
        self.assertEqual(answer["intent"], "out_of_scope")
        self.assertEqual(answer["status"], "out_of_scope")
        self.assertFalse(answer["grounded"])
        self.assertEqual(answer["contexts"], [])
        self.assertNotIn(self.engine.hospital.hotline, answer["answer"])

    def test_general_knowledge_queries_are_rejected(self):
        cases = (
            "Thủ đô nước Pháp là gì?",
            "Ai là tổng thống Mỹ?",
            "Hôm nay thời tiết thế nào?",
            "2 cộng 2 bằng mấy?",
            "Dịch vụ cloud nào tốt?",
            "Khoa học máy tính là gì?",
        )
        for query in cases:
            with self.subTest(query=query):
                answer = self.engine.answer(query)
                self.assertEqual(answer["status"], "out_of_scope")
                self.assertFalse(answer["grounded"])
                self.assertEqual(answer["contexts"], [])
                self.assertNotIn(self.engine.hospital.hotline, answer["answer"])
                self.assertNotIn("tầm soát", answer["answer"].lower())

    def test_in_scope_low_confidence_query_does_not_return_unrelated_entity(self):
        answer = self.engine.answer("Bệnh viện có wifi không?")
        self.assertEqual(answer["status"], "insufficient_context")
        self.assertFalse(answer["grounded"])
        self.assertEqual(answer["contexts"], [])
        self.assertNotIn("bãi đỗ xe", answer["answer"].lower())

    def test_grounded_payload_and_contact_details_are_not_repeated(self):
        answer = self.engine.answer("Bệnh viện Demo ở đâu?")
        self.assertEqual(answer["status"], "grounded")
        self.assertTrue(answer["grounded"])
        self.assertEqual(answer["answer"].count("0000 0000"), 1)
        self.assertEqual(answer["answer"].count("Số 1 Đường Ví Dụ"), 1)

    def test_empty_query_is_safe(self):
        # Không được crash với query rỗng/toàn khoảng trắng.
        self.assertEqual(self.engine.search("   ", top_k=3), [])
        answer = self.engine.answer("")
        self.assertEqual(answer["contexts"], [])

    def test_use_dense_flag_lexical_path(self):
        # use_dense=False luôn chạy (đường lexical), không phụ thuộc artifact dense.
        result = self.engine.search("Gói Tim mạch Nâng cao giá bao nhiêu?", top_k=1, use_dense=False)[0]
        self.assertEqual(result.entity.entity_id, "package_goi-tim-mach-nang-cao")

    def test_dense_attribute_present(self):
        # Thuộc tính dense luôn tồn tại; None khi thiếu lib/artifact (fallback an toàn).
        self.assertTrue(hasattr(self.engine, "dense"))
        self.assertEqual(self.engine.dense_enabled, self.engine.dense is not None)


class HospitalDatasetTest(unittest.TestCase):
    """The hospital name, hotline and dataset path come from configuration."""

    def write_dataset(self, folder, *records):
        path = Path(folder) / "hospital.jsonl"
        path.write_text("\n".join(json.dumps(item, ensure_ascii=False) for item in records), encoding="utf-8")
        return path

    def test_default_path_is_the_sample(self):
        with mock.patch.dict(os.environ, {"HOSPITAL_DATA_PATH": ""}):
            self.assertEqual(default_jsonl_path(), SAMPLE_JSONL_PATH)

    def test_path_can_be_configured(self):
        root = SAMPLE_JSONL_PATH.parent.parent
        with mock.patch.dict(os.environ, {"HOSPITAL_DATA_PATH": "data/hospital.jsonl"}):
            self.assertEqual(default_jsonl_path(), root / "data" / "hospital.jsonl")
        with mock.patch.dict(os.environ, {"HOSPITAL_DATA_PATH": "/srv/hospital.jsonl"}):
            self.assertEqual(default_jsonl_path(), Path("/srv/hospital.jsonl"))

    def test_answers_use_the_configured_hospital(self):
        record = {
            "entity_id": "hospital_main",
            "entity_type": "hospital_info",
            "canonical_name": "Bệnh viện Đa khoa Kiểm Thử",
            "aliases": ["Bệnh viện Kiểm Thử"],
            "address": "Số 9 Đường Mẫu",
            "hotline": "0000 9999",
        }
        with tempfile.TemporaryDirectory() as folder:
            engine = RagEngine(self.write_dataset(folder, record))
        self.assertEqual(engine.hospital.name, "Bệnh viện Kiểm Thử")
        self.assertIn("Bệnh viện Kiểm Thử", engine.answer("Thủ đô nước Pháp là gì?")["answer"])
        self.assertIn("0000 9999", engine.answer("Bệnh viện có wifi không?")["answer"])
        self.assertIn("0000 9999", engine.answer("tôi bị sốt nên uống thuốc gì")["answer"])
        self.assertTrue(engine.is_query_in_scope("Kiểm Thử mở cửa lúc mấy giờ"))

    def test_dataset_without_hospital_info_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write_dataset(folder, {"entity_id": "faq_1", "entity_type": "faq", "question": "?"})
            with self.assertRaisesRegex(ValueError, "hospital_info"):
                RagEngine(path)


if __name__ == "__main__":
    unittest.main()
