from django.db import models
from django.contrib.auth.models import User

class Bank(models.Model):
    """Bank model representing bank details"""
    bank_name = models.CharField(max_length=100)
    ac_no = models.CharField(max_length=50, unique=True)
    ifsc = models.CharField(max_length=20)
    branch = models.CharField(max_length=100)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    
    def __str__(self):
        return f"{self.bank_name} - {self.ac_no}"

class Company(models.Model):
    """Company model representing a business entity"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    gstin = models.CharField(max_length=15, unique=True)
    address = models.TextField()
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    primary_bank = models.ForeignKey(Bank, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return self.name

class State(models.Model):
    """State model"""
    name = models.CharField(max_length=100)
    
    def __str__(self):
        return self.name

class City(models.Model):
    """City model with state association"""
    belongs = models.ForeignKey(State, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)
    
    def __str__(self):
        return f"{self.name}, {self.belongs.name}"

class Customer(models.Model):
    """Customer model belonging to a company"""
    belongs = models.ForeignKey(Company, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    gstin = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField()
    city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True, blank=True)
    phone = models.CharField(max_length=20)
    
    def __str__(self):
        return self.name

class Item(models.Model):
    """Item model for products/services"""
    belongs = models.ForeignKey(Company, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50)
    
    class Meta:
        unique_together = ('belongs', 'code')
    
    def __str__(self):
        return f"{self.code} - {self.name}"

class FinancialYear(models.Model):
    """Financial Year model for a company"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    start_year = models.IntegerField()
    end_year = models.IntegerField()
    
    class Meta:
        unique_together = ('company', 'start_year', 'end_year')
    
    def __str__(self):
        return f"{self.start_year}-{self.end_year}"

class Invoice(models.Model):
    """Main Invoice model"""
    from_company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='invoices_issued')
    to_customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='invoices_received')
    fy = models.ForeignKey(FinancialYear, on_delete=models.CASCADE)
    date = models.DateField()
    invoice_no = models.CharField(max_length=50)
    net_discount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    net_charges = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    class Meta:
        unique_together = ('from_company', 'invoice_no')
    
    def __str__(self):
        return f"Invoice #{self.invoice_no}"

class InvoiceItem(models.Model):
    """Line items for an invoice"""
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='items')
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    tax = models.DecimalField(max_digits=5, decimal_places=2, default=0)  # Percentage
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    rate = models.DecimalField(max_digits=12, decimal_places=2)
    item_discount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    item_charges = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    class Meta:
        ordering = ['id']
    
    def __str__(self):
        return f"{self.item.name} - {self.quantity} x {self.rate}"
    
    @property
    def subtotal(self):
        return self.quantity * self.rate
    
    @property
    def net_amount(self):
        subtotal = self.subtotal
        return subtotal - self.item_discount + self.item_charges