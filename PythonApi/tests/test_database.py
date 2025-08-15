import pytest
import sys
from pathlib import Path
from decimal import Decimal
sys.path.append(str(Path(__file__).parent.parent))

from database import InMemoryDatabase
from models import Product


class TestInMemoryDatabase:
    """Unit tests for the InMemoryDatabase class"""
    
    def setup_method(self):
        """Create a fresh database instance for each test"""
        self.db = InMemoryDatabase()
    
    def test_initial_state(self):
        """Test that database starts empty"""
        products = self.db.get_all_products()
        assert products == []
        assert len(products) == 0
    
    def test_create_single_product(self):
        """Test creating a single product"""
        product_id = self.db.create_product(
            name="Test Product",
            sku="TEST-001", 
            quantity=10,
            price=Decimal("19.99"),
            description="A test product"
        )
        assert product_id == 1
        
        products = self.db.get_all_products()
        assert len(products) == 1
        assert products[0].id == 1
        assert products[0].name == "Test Product"
        assert products[0].sku == "TEST-001"
        assert products[0].quantity == 10
        assert products[0].price == Decimal("19.99")
        assert products[0].description == "A test product"
    
    def test_create_product_without_description(self):
        """Test creating a product without description"""
        product_id = self.db.create_product(
            name="No Description Product",
            sku="NO-DESC-001",
            quantity=5,
            price=Decimal("9.99")
        )
        assert product_id == 1
        
        products = self.db.get_all_products()
        assert len(products) == 1
        assert products[0].description is None
    
    def test_create_multiple_products(self):
        """Test creating multiple products with unique IDs"""
        id1 = self.db.create_product("Product 1", "PROD-001", 10, Decimal("10.00"))
        id2 = self.db.create_product("Product 2", "PROD-002", 20, Decimal("20.00"))
        id3 = self.db.create_product("Product 3", "PROD-003", 30, Decimal("30.00"))
        
        assert id1 == 1
        assert id2 == 2
        assert id3 == 3
        
        products = self.db.get_all_products()
        assert len(products) == 3
        assert products[0].name == "Product 1"
        assert products[1].name == "Product 2"
        assert products[2].name == "Product 3"
    
    def test_update_existing_product(self):
        """Test updating an existing product"""
        product_id = self.db.create_product(
            "Original Product", 
            "ORIG-001", 
            5, 
            Decimal("15.99"),
            "Original description"
        )
        
        success = self.db.update_product(
            id=product_id,
            name="Updated Product",
            sku="UPD-001",
            quantity=15,
            price=Decimal("25.99"),
            description="Updated description"
        )
        assert success == True
        
        product = self.db.get_product_by_id(product_id)
        assert product is not None
        assert product.name == "Updated Product"
        assert product.sku == "UPD-001"
        assert product.quantity == 15
        assert product.price == Decimal("25.99")
        assert product.description == "Updated description"
    
    def test_update_nonexistent_product(self):
        """Test updating a product that doesn't exist"""
        success = self.db.update_product(999, "Name", "SKU", 10, Decimal("10.00"))
        assert success == False
    
    def test_delete_existing_product(self):
        """Test deleting an existing product"""
        id1 = self.db.create_product("Product 1", "PROD-001", 10, Decimal("10.00"))
        id2 = self.db.create_product("Product 2", "PROD-002", 20, Decimal("20.00"))
        
        success = self.db.delete_product(id1)
        assert success == True
        
        products = self.db.get_all_products()
        assert len(products) == 1
        assert products[0].id == id2
        assert products[0].name == "Product 2"
    
    def test_delete_nonexistent_product(self):
        """Test deleting a product that doesn't exist"""
        success = self.db.delete_product(999)
        assert success == False
    
    def test_get_product_by_id(self):
        """Test retrieving a specific product by ID"""
        id1 = self.db.create_product("Product 1", "PROD-001", 10, Decimal("10.00"))
        id2 = self.db.create_product("Product 2", "PROD-002", 20, Decimal("20.00"))
        
        product = self.db.get_product_by_id(id1)
        assert product is not None
        assert product.id == id1
        assert product.name == "Product 1"
        
        product = self.db.get_product_by_id(id2)
        assert product is not None
        assert product.id == id2
        assert product.name == "Product 2"
        
        product = self.db.get_product_by_id(999)
        assert product is None
    
    def test_delete_and_update_sequence(self):
        """Test the sequence: create 2 products, delete second, update first"""
        id1 = self.db.create_product("First Product", "FIRST-001", 10, Decimal("10.00"))
        id2 = self.db.create_product("Second Product", "SECOND-001", 20, Decimal("20.00"))
        
        # Delete the second product
        success = self.db.delete_product(id2)
        assert success == True
        
        # Update the first product
        success = self.db.update_product(
            id=id1,
            name="Updated First Product",
            sku="UPDATED-001",
            quantity=15,
            price=Decimal("15.99"),
            description="Updated description"
        )
        assert success == True
        
        # Verify the update worked
        product = self.db.get_product_by_id(id1)
        assert product is not None
        assert product.name == "Updated First Product"
        assert product.sku == "UPDATED-001"
        assert product.quantity == 15
        
        # Verify only one product remains
        products = self.db.get_all_products()
        assert len(products) == 1
    
    def test_id_persistence_after_deletion(self):
        """Test that IDs continue incrementing even after deletions"""
        id1 = self.db.create_product("Product 1", "PROD-001", 10, Decimal("10.00"))
        id2 = self.db.create_product("Product 2", "PROD-002", 20, Decimal("20.00"))
        
        # Delete all products
        self.db.delete_product(id1)
        self.db.delete_product(id2)
        
        # Create new products - IDs should continue from 3
        id3 = self.db.create_product("Product 3", "PROD-003", 30, Decimal("30.00"))
        id4 = self.db.create_product("Product 4", "PROD-004", 40, Decimal("40.00"))
        
        assert id3 == 3
        assert id4 == 4
        
        products = self.db.get_all_products()
        assert len(products) == 2
        assert products[0].id == 3
        assert products[1].id == 4
    
    def test_concurrent_operations(self):
        """Test thread safety with concurrent operations"""
        import threading
        
        results = []
        
        def create_products():
            for i in range(10):
                product_id = self.db.create_product(
                    f"Concurrent Product {i}",
                    f"CONC-{i:03d}",
                    i + 1,
                    Decimal(f"{i + 1}.99")
                )
                results.append(product_id)
        
        # Create multiple threads
        threads = [threading.Thread(target=create_products) for _ in range(3)]
        
        # Start all threads
        for t in threads:
            t.start()
        
        # Wait for completion
        for t in threads:
            t.join()
        
        # Check that we have 30 products with unique IDs
        products = self.db.get_all_products()
        assert len(products) == 30
        assert len(set(results)) == 30  # All IDs should be unique
    
    def test_decimal_precision(self):
        """Test that decimal precision is maintained"""
        product_id = self.db.create_product(
            "Precision Product",
            "PREC-001",
            1,
            Decimal("123.4567")
        )
        
        product = self.db.get_product_by_id(product_id)
        assert product.price == Decimal("123.4567")
        
        # Update with different precision
        self.db.update_product(
            id=product_id,
            name="Precision Product",
            sku="PREC-001",
            quantity=1,
            price=Decimal("999.99")
        )
        
        updated_product = self.db.get_product_by_id(product_id)
        assert updated_product.price == Decimal("999.99")
    
    def test_zero_quantity_and_price(self):
        """Test products with zero quantity and price"""
        product_id = self.db.create_product(
            "Free Product",
            "FREE-001",
            0,
            Decimal("0.00"),
            "A free product with zero quantity"
        )
        
        product = self.db.get_product_by_id(product_id)
        assert product.quantity == 0
        assert product.price == Decimal("0.00")