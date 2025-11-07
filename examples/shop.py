"""Example e-commerce functions for testing DIA"""


def calculate_discount(price, discount_percent):
    """Calculate the final price after applying a discount percentage.
    
    Args:
        price: Original price of the item
        discount_percent: Discount percentage (0-100)
        
    Returns:
        Final price after discount
    """
    return price * (1 - discount_percent / 100)


def validate_email(email):
    """Validate an email address format.
    
    Args:
        email: Email address to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not email or '@' not in email:
        return False
    
    parts = email.split('@')
    if len(parts) != 2:
        return False
    
    username, domain = parts
    return len(username) > 0 and len(domain) > 0 and '.' in domain


class ShoppingCart:
    """Shopping cart for managing items"""
    
    def __init__(self):
        self.items = []
    
    def add_item(self, item_id, name, price, quantity=1):
        """Add an item to the cart.
        
        Args:
            item_id: Unique item identifier
            name: Item name
            price: Item price
            quantity: Number of items to add
        """
        self.items.append({
            'id': item_id,
            'name': name,
            'price': price,
            'quantity': quantity
        })
    
    def calculate_total(self):
        """Calculate the total price of all items in the cart.
        
        Returns:
            Total price
        """
        total = 0
        for item in self.items:
            total += item['price'] * item['quantity']
        return total
    
    async def apply_coupon(self, coupon_code):
        """Apply a coupon code to the cart.
        
        Args:
            coupon_code: Coupon code to apply
            
        Returns:
            Discount amount
        """
        # Simulate async coupon validation
        if not coupon_code:
            return 0
        
        # Mock: 10% discount for any valid code
        return self.calculate_total() * 0.1


async def fetch_product_details(product_id, api_url):
    """Fetch product details from an API.
    
    Args:
        product_id: Product ID to fetch
        api_url: API endpoint URL
        
    Returns:
        Product details dictionary
    """
    # This would normally make an API call
    return {
        'id': product_id,
        'name': 'Sample Product',
        'price': 99.99
    }
