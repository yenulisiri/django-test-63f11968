from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.valid_data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': 'add',
        }
        self.invalid_data_divide_by_zero = {
            'num1': 10.0,
            'num2': 0.0,
            'operation': 'divide',
        }
        self.invalid_data_non_numeric = {
            'num1': 'abc',
            'num2': 5.0,
            'operation': 'add',
        }

    def test_serializer_valid_data(self):
        serializer = CalculationSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.num1, 10.0)
        self.assertEqual(calculation.num2, 5.0)
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, 15.0)  # Check calculated result

    def test_serializer_invalid_data_divide_by_zero(self):
        serializer = CalculationSerializer(data=self.invalid_data_divide_by_zero)
        self.assertFalse(serializer.is_valid())
        self.assertEqual(serializer.errors['non_field_errors'], ['Cannot divide by zero.'])

    def test_serializer_invalid_data_non_numeric(self):
        serializer = CalculationSerializer(data=self.invalid_data_non_numeric)
        self.assertFalse(serializer.is_valid())
        self.assertIn('num1', serializer.errors)