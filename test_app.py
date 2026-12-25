import unittest
import tempfile
from pathlib import Path
from fastapi.testclient import TestClient
import app as inventory

class InventoryAPITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.TemporaryDirectory()
        inventory.DB_PATH = Path(cls.temp_dir.name) / "test_inventory.db"
        inventory.INPUT_CSV = Path(cls.temp_dir.name) / "no_seed.csv"
        inventory.init_db()
        cls.client = TestClient(inventory.app)

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        cls.temp_dir.cleanup()

    def setUp(self):
        with inventory.get_connection() as conn:
            conn.execute("DELETE FROM stock")
            conn.commit()

    def payload(self, **changes):
        data = {
            "sku": "TEST-001", "name": "Synthetic Test Item",
            "quantity": 10, "reorder_level": 3, "role": "owner"
        }
        data.update(changes)
        return data

    def test_create_read_update_delete(self):
        created = self.client.post("/stock", json=self.payload())
        self.assertEqual(created.status_code, 201)
        stock_id = created.json()["id"]
        self.assertEqual(self.client.get(f"/stock/{stock_id}").status_code, 200)
        updated = self.client.put(
            f"/stock/{stock_id}", json=self.payload(quantity=15)
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json()["quantity"], 15)
        deleted = self.client.delete(f"/stock/{stock_id}")
        self.assertEqual(deleted.status_code, 200)
        self.assertEqual(self.client.get(f"/stock/{stock_id}").status_code, 404)

    def test_negative_quantity_rejected(self):
        response = self.client.post("/stock", json=self.payload(quantity=-1))
        self.assertEqual(response.status_code, 422)
        self.assertEqual(self.client.get("/stock").json(), [])

    def test_empty_list_is_valid(self):
        response = self.client.get("/stock")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_missing_required_field_rejected(self):
        data = self.payload()
        del data["name"]
        response = self.client.post("/stock", json=data)
        self.assertEqual(response.status_code, 422)

if __name__ == "__main__":
    unittest.main(verbosity=2)
