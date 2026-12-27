"""CPU-only tests for contract, prompt, parsing, and mocked inference."""

import unittest
from unittest.mock import patch

from inference.contract import empty_lead_data, is_qualified, merge_lead_data, validate_input
from inference.model import extract_json, infer
from prompts.system_prompt import SYSTEM_PROMPT


class ContractTests(unittest.TestCase):
    def test_empty_data_and_qualification(self):
        lead = empty_lead_data()
        self.assertFalse(is_qualified(lead))
        lead.update(business_type="retail", needs="CRM", budget="$500", timeline="next month")
        self.assertTrue(is_qualified(lead))

    def test_validation(self):
        self.assertEqual(validate_input(" hi ", [], {})["message"], "hi")
        with self.assertRaises(ValueError):
            validate_input("  ", [], {})
        with self.assertRaises(ValueError):
            validate_input("hello", [{"role": "tool", "content": "x"}], {})
        with self.assertRaises(TypeError):
            validate_input("hello", "bad", {})

    def test_merge_preserves_existing(self):
        old = empty_lead_data()
        old["budget"] = "$1,000"
        merged = merge_lead_data(old, {"budget": None, "needs": "inventory system", "unknown": "x"})
        self.assertEqual(merged["budget"], "$1,000")
        self.assertEqual(merged["needs"], "inventory system")


class PromptAndParsingTests(unittest.TestCase):
    def test_prompt_has_schema_and_rules(self):
        self.assertIn("lead_updates", SYSTEM_PROMPT)
        self.assertIn("one relevant", SYSTEM_PROMPT)
        self.assertIn("budget", SYSTEM_PROMPT)

    def test_json_extraction(self):
        self.assertEqual(extract_json('```json\n{"reply":"Hi","lead_updates":{}}\n```')["reply"], "Hi")
        self.assertIsNone(extract_json("not json"))
        self.assertIsNone(extract_json(""))

    @patch("inference.model._load_model")
    def test_inference_merge_and_history(self, load):
        class FakeTokenizer:
            eos_token_id = 0
            def apply_chat_template(self, messages, **kwargs):
                self.messages = messages
                return "rendered"
            def __call__(self, text, **kwargs):
                class Tensor:
                    shape = (1, 1)
                    def to(self, device): return self
                return {"input_ids": Tensor()}
            def decode(self, tokens, **kwargs):
                return '{"reply":"What timeline works?","lead_updates":{"needs":"POS system"}}'
        class FakeModel:
            def parameters(self):
                class Param:
                    device = "cpu"
                return iter([Param()])
            def generate(self, **kwargs):
                class Generated:
                    def __getitem__(self, key): return self
                return Generated()
        tokenizer = FakeTokenizer()
        load.return_value = (FakeModel(), tokenizer)
        old = empty_lead_data()
        old["budget"] = "$2,000"
        result = infer("Need a POS system", [{"role": "user", "content": "We run a shop"}], old)
        self.assertEqual(result["lead_data"]["budget"], "$2,000")
        self.assertEqual(result["lead_data"]["needs"], "POS system")
        self.assertEqual(tokenizer.messages[1]["content"], "We run a shop")

    @patch("inference.model._load_model")
    def test_malformed_response_keeps_existing_lead(self, load):
        class FakeTokenizer:
            eos_token_id = 0
            def apply_chat_template(self, messages, **kwargs): return "rendered"
            def __call__(self, text, **kwargs):
                class Tensor:
                    shape = (1, 1)
                    def to(self, device): return self
                return {"input_ids": Tensor()}
            def decode(self, tokens, **kwargs): return "not valid json"
        class FakeModel:
            def parameters(self):
                class Param: device = "cpu"
                return iter([Param()])
            def generate(self, **kwargs):
                class Generated:
                    def __getitem__(self, key): return self
                return Generated()
        load.return_value = (FakeModel(), FakeTokenizer())
        old = empty_lead_data()
        old["business_type"] = "retailer"
        result = infer("Hi", [], old)
        self.assertIn("Sorry", result["reply"])
        self.assertEqual(result["lead_data"]["business_type"], "retailer")
        self.assertFalse(result["is_qualified"])


if __name__ == "__main__":
    unittest.main()
