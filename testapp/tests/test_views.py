from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)  # Authenticate the client
        self.calculation1 = Calculation.objects.create(num1=5.0, num2=3.0, operation='add', result=8.0)
        self.calculation2 = Calculation.objects.create(num1=10.0, num2=2.0, operation='multiply', result=20.0)
        self.list_url = reverse('calculation-list')


    def test_get_endpoint_list(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2) #checking for 2 pre-existing calculations

    def test_get_endpoint_detail(self):
        detail_url = reverse('calculation-detail', kwargs={'pk': self.calculation1.pk})
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 5.0)
        self.assertEqual(response.data['num2'], 3.0)

    def test_get_endpoint_detail_not_found(self):
        detail_url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data, {"error": "Calculation not found."})


    def test_post_endpoint_valid(self):
        data = {'num1': 2.5, 'num2': 3.7, 'operation': 'add'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Calculation.objects.count(), 3)  # One new calculation
        self.assertEqual(response.data['num1'], 2.5)
        self.assertEqual(response.data['num2'], 3.7)
        self.assertEqual(response.data['result'], 6.2) # Assert the sum of float1 and float2 (6.2)

    def test_post_endpoint_addition_with_zero_and_negative(self):
        data = {'num1': 0.0, 'num2': -5.1, 'operation': 'add'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Calculation.objects.count(), 3)  # One new calculation
        self.assertEqual(response.data['num1'], 0.0)
        self.assertEqual(response.data['num2'], -5.1)
        self.assertEqual(response.data['result'], -5.1)

    def test_post_endpoint_invalid_input_type(self):
        data = {'num1': 'abc', 'num2': 4.0, 'operation': 'add'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Calculation.objects.count(), 2) #checking that count remains the same
        self.assertIn('num1', response.data)


    def test_post_endpoint_division_by_zero(self):
        data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Calculation.objects.count(), 2)
        self.assertIn('non_field_errors', response.data)
        self.assertEqual(response.data['non_field_errors'], ['Cannot divide by zero.'])

    def test_post_endpoint_subtract_two_positive_floats(self):
        data = {'num1': 10.5, 'num2': 5.2, 'operation': 'subtract'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Calculation.objects.count(), 3)
        self.assertEqual(response.data['result'], 5.3)

    def test_post_endpoint_subtract_negative_from_positive(self):
        data = {'num1': 10.0, 'num2': -5.0, 'operation': 'subtract'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Calculation.objects.count(), 3)
        self.assertEqual(response.data['result'], 15.0)

    def test_post_endpoint_multiply_two_positive_floats(self):
        data = {'num1': 2.5, 'num2': 4.0, 'operation': 'multiply'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Calculation.objects.count(), 3)
        self.assertEqual(response.data['result'], 10.0)

    def test_post_endpoint_multiply_positive_and_negative(self):
        data = {'num1': 5.0, 'num2': -2.0, 'operation': 'multiply'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Calculation.objects.count(), 3)
        self.assertEqual(response.data['result'], -10.0)

    def test_put_endpoint_valid(self):
        detail_url = reverse('calculation-detail', kwargs={'pk': self.calculation1.pk})
        data = {'num1': 7.0, 'num2': 2.0, 'operation': 'add'}
        response = self.client.put(detail_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 7.0)
        self.assertEqual(response.data['num2'], 2.0)
        self.assertEqual(response.data['result'], 9.0)

    def test_delete_endpoint(self):
        detail_url = reverse('calculation-detail', kwargs={'pk': self.calculation1.pk})
        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 1) #checking one record remains