import pytest
import sys
from pathlib import Path
from decimal import Decimal
sys.path.append(str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient
from main import app
from database import db


@pytest.fixture(autouse=True)
def reset_database():
    """Reset the database before each test"""
    db._products.clear()
    db._next_id = 1
    yield
    db._products.clear()
    db._next_id = 1


class TestProductAPI:
    """Integration tests for the Product API endpoints"""
    
    def setup_method(self):
        """Create a test client for each test"""
        self.client = TestClient(app)
    
    def test_get_empty_products(self):
        """Test getting products when database is empty"""
        response = self.client.get("/api/Products")
        assert response.status_code == 200
        assert response.json() == []
    
    def test_create_product(self):
        """Test creating a new product"""
        response = self.client.post(
            "/api/Products",
            json={
                "name": "Test Product",
                "sku": "TEST-001",
                "quantity": 10,
                "price": "19.99",
                "description": "A test product"
            }
        )
        assert response.status_code == 200
        assert response.json() == 1
        
        # Verify it was created
        response = self.client.get("/api/Products")
        assert response.status_code == 200
        products = response.json()
        assert len(products) == 1
        assert products[0]["id"] == 1
        assert products[0]["name"] == "Test Product"
        assert products[0]["sku"] == "TEST-001"
        assert products[0]["quantity"] == 10
        assert products[0]["price"] == "19.99"
        assert products[0]["description"] == "A test product"
    
    def test_create_product_without_description(self):
        """Test creating a product without description"""
        response = self.client.post(
            "/api/Products",
            json={
                "name": "No Description Product",
                "sku": "NO-DESC-001",
                "quantity": 5,
                "price": "9.99"
            }
        )
        assert response.status_code == 200
        assert response.json() == 1
        
        # Verify it was created
        response = self.client.get("/api/Products")
        products = response.json()
        assert len(products) == 1
        assert products[0]["description"] is None
    
    def test_create_multiple_products(self):
        """Test creating multiple products"""
        products_data = [
            {"name": "Product 1", "sku": "PROD-001", "quantity": 10, "price": "10.00"},
            {"name": "Product 2", "sku": "PROD-002", "quantity": 20, "price": "20.00"},
            {"name": "Product 3", "sku": "PROD-003", "quantity": 30, "price": "30.00"}
        ]
        created_ids = []
        
        for product_data in products_data:
            response = self.client.post("/api/Products", json=product_data)
            assert response.status_code == 200
            created_ids.append(response.json())
        
        assert created_ids == [1, 2, 3]
        
        # Verify all were created
        response = self.client.get("/api/Products")
        products = response.json()
        assert len(products) == 3
        for i, product in enumerate(products):
            assert product["id"] == i + 1
            assert product["name"] == products_data[i]["name"]
            assert product["sku"] == products_data[i]["sku"]
    
    def test_update_product(self):
        """Test updating an existing product"""
        # Create a product
        create_response = self.client.post(
            "/api/Products",
            json={
                "name": "Original Product",
                "sku": "ORIG-001",
                "quantity": 5,
                "price": "15.99",
                "description": "Original description"
            }
        )
        product_id = create_response.json()
        
        # Update it
        update_response = self.client.put(
            f"/api/Products/{product_id}",
            json={
                "name": "Updated Product",
                "sku": "UPD-001",
                "quantity": 15,
                "price": "25.99",
                "description": "Updated description"
            }
        )
        assert update_response.status_code == 200
        
        # Verify the update
        response = self.client.get("/api/Products")
        products = response.json()
        assert len(products) == 1
        assert products[0]["name"] == "Updated Product"
        assert products[0]["sku"] == "UPD-001"
        assert products[0]["quantity"] == 15
        assert products[0]["price"] == "25.99"
        assert products[0]["description"] == "Updated description"
    
    def test_update_nonexistent_product(self):
        """Test updating a product that doesn't exist"""
        response = self.client.put(
            "/api/Products/999",
            json={
                "name": "Updated",
                "sku": "UPD-999",
                "quantity": 10,
                "price": "10.00"
            }
        )
        assert response.status_code == 404
        assert response.json()["detail"] == "Product not found"
    
    def test_delete_product(self):
        """Test deleting an existing product"""
        # Create two products
        response1 = self.client.post("/api/Products", json={
            "name": "Product 1", "sku": "PROD-001", "quantity": 10, "price": "10.00"
        })
        id1 = response1.json()
        response2 = self.client.post("/api/Products", json={
            "name": "Product 2", "sku": "PROD-002", "quantity": 20, "price": "20.00"
        })
        id2 = response2.json()
        
        # Delete the first one
        delete_response = self.client.delete(f"/api/Products/{id1}")
        assert delete_response.status_code == 200
        
        # Verify only second remains
        response = self.client.get("/api/Products")
        products = response.json()
        assert len(products) == 1
        assert products[0]["id"] == id2
        assert products[0]["name"] == "Product 2"
    
    def test_delete_nonexistent_product(self):
        """Test deleting a product that doesn't exist"""
        response = self.client.delete("/api/Products/999")
        assert response.status_code == 404
        assert response.json()["detail"] == "Product not found"
    
    def test_bug_scenario_delete_then_update(self):
        """Test the specific sequence: create 2, delete 2nd, update 1st"""
        # Create two products
        response1 = self.client.post("/api/Products", json={
            "name": "First Product", "sku": "FIRST-001", "quantity": 10, "price": "10.00"
        })
        id1 = response1.json()
        response2 = self.client.post("/api/Products", json={
            "name": "Second Product", "sku": "SECOND-001", "quantity": 20, "price": "20.00"
        })
        id2 = response2.json()
        
        # Delete the second product
        delete_response = self.client.delete(f"/api/Products/{id2}")
        assert delete_response.status_code == 200
        
        # Update the first product
        update_response = self.client.put(
            f"/api/Products/{id1}",
            json={
                "name": "Updated First Product",
                "sku": "UPDATED-001",
                "quantity": 15,
                "price": "15.99",
                "description": "Updated description"
            }
        )
        assert update_response.status_code == 200
        
        # Verify the update worked
        response = self.client.get("/api/Products")
        products = response.json()
        assert len(products) == 1
        assert products[0]["id"] == id1
        assert products[0]["name"] == "Updated First Product"
        assert products[0]["sku"] == "UPDATED-001"
        assert products[0]["quantity"] == 15
    
    def test_complex_workflow(self):
        """Test a complex workflow with multiple operations"""
        # Create 3 products
        ids = []
        for i in range(1, 4):
            response = self.client.post("/api/Products", json={
                "name": f"Product {i}",
                "sku": f"PROD-{i:03d}",
                "quantity": i * 10,
                "price": f"{i * 10}.00"
            })
            ids.append(response.json())
        
        # Update the middle one
        self.client.put(
            f"/api/Products/{ids[1]}",
            json={
                "name": "Middle Updated",
                "sku": "MIDDLE-UPD",
                "quantity": 99,
                "price": "99.99",
                "description": "Updated middle product"
            }
        )
        
        # Delete the first one
        self.client.delete(f"/api/Products/{ids[0]}")
        
        # Create a new one
        response = self.client.post("/api/Products", json={
            "name": "New Product",
            "sku": "NEW-001",
            "quantity": 5,
            "price": "5.00"
        })
        new_id = response.json()
        
        # Get all products
        response = self.client.get("/api/Products")
        products = response.json()
        
        # Should have 3 products
        assert len(products) == 3
        
        # Check the remaining products
        product_ids = [p["id"] for p in products]
        assert ids[1] in product_ids  # Middle one still exists
        assert ids[2] in product_ids  # Last one still exists
        assert new_id in product_ids  # New one exists
        
        # Check the updated one
        middle_product = next(p for p in products if p["id"] == ids[1])
        assert middle_product["name"] == "Middle Updated"
        assert middle_product["sku"] == "MIDDLE-UPD"
        assert middle_product["quantity"] == 99
    
    def test_cors_headers(self):
        """Test that CORS headers are properly set"""
        # Make a request with an Origin header to trigger CORS
        response = self.client.get(
            "/api/Products",
            headers={"Origin": "http://localhost:3000"}
        )
        assert response.status_code == 200
        # CORS headers should be present in the response
        assert "access-control-allow-origin" in response.headers
        assert response.headers["access-control-allow-origin"] == "*"
        assert "access-control-allow-credentials" in response.headers
    
    def test_decimal_price_handling(self):
        """Test products with various decimal prices"""
        test_prices = ["0.01", "9.99", "100.00", "999.99", "1234.56"]
        
        for i, price in enumerate(test_prices):
            response = self.client.post(
                "/api/Products",
                json={
                    "name": f"Product {i+1}",
                    "sku": f"PRICE-{i+1:03d}",
                    "quantity": 1,
                    "price": price
                }
            )
            assert response.status_code == 200
        
        # Verify all prices were stored correctly
        products = self.client.get("/api/Products").json()
        assert len(products) == len(test_prices)
        
        for i, product in enumerate(products):
            assert product["price"] == test_prices[i]
    
    def test_zero_quantity_and_price(self):
        """Test products with zero quantity and price"""
        response = self.client.post(
            "/api/Products",
            json={
                "name": "Free Product",
                "sku": "FREE-001",
                "quantity": 0,
                "price": "0.00",
                "description": "A free product with zero quantity"
            }
        )
        assert response.status_code == 200
        
        products = self.client.get("/api/Products").json()
        assert len(products) == 1
        assert products[0]["quantity"] == 0
        assert products[0]["price"] == "0.00"
    
    def test_special_characters_in_fields(self):
        """Test products with special characters"""
        special_products = [
            {
                "name": "Product with émojis 🎉🚀",
                "sku": "EMOJI-001",
                "quantity": 1,
                "price": "10.00"
            },
            {
                "name": "Product with <html>tags</html>",
                "sku": "HTML-001", 
                "quantity": 1,
                "price": "20.00"
            },
            {
                "name": "Product with \"quotes\" and 'apostrophes'",
                "sku": "QUOTE-001",
                "quantity": 1,
                "price": "30.00"
            }
        ]
        
        for product_data in special_products:
            response = self.client.post("/api/Products", json=product_data)
            assert response.status_code == 200
        
        products = self.client.get("/api/Products").json()
        assert len(products) == len(special_products)
        
        for i, product in enumerate(products):
            assert product["name"] == special_products[i]["name"]
            assert product["sku"] == special_products[i]["sku"]
    
    def test_validation_errors(self):
        """Test API validation for invalid data"""
        # Missing required fields
        response = self.client.post(
            "/api/Products",
            json={"name": "Incomplete Product"}
        )
        assert response.status_code == 422
        
        # Invalid price format
        response = self.client.post(
            "/api/Products",
            json={
                "name": "Invalid Price Product",
                "sku": "INVALID-001",
                "quantity": 1,
                "price": "not-a-number"
            }
        )
        assert response.status_code == 422
        
        # Negative quantity
        response = self.client.post(
            "/api/Products",
            json={
                "name": "Negative Quantity Product",
                "sku": "NEG-001",
                "quantity": -1,
                "price": "10.00"
            }
        )
        # Note: This should pass since we don't have validation for negative quantities
        # If you want to add this validation, you'd need to update the model
        assert response.status_code == 200