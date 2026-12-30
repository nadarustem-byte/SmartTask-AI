

from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient

from .models import Task


class TaskAuthenticationTests(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.nada = User.objects.create_user(
            username='nada',
            password='NadaTest123!'
        )

        self.mohamed = User.objects.create_user(
            username='mohamed',
            password='MohamedTest123!'
        )

        self.mohamed_task = Task.objects.create(
            title='Mohamed Private Task',
            description='Private task for Mohamed',
            status='pending',
            assigned_to=self.mohamed
        )

    def test_search_tasks_by_title(self):

        from .models import Task

        Task.objects.create(
            title='Design Homepage',
            description='Website design',
            status='pending',
            assigned_to=self.nada
        )

        self.client.force_authenticate(user=self.nada)

        response = self.client.get(
            '/api/tasks/?search=Design'
        )

        self.assertEqual(response.data['count'], 1)
        self.assertEqual(
            response.data['results'][0]['title'],
            'Design Homepage'
        )

    def test_task_pagination(self):

        for i in range(6):
            Task.objects.create(
                title=f'Test Task {i}',
                status='pending',
                assigned_to=self.nada
            )

        self.client.force_authenticate(user=self.nada)

        response = self.client.get(
            '/api/tasks/?page_size=2'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 6)
        self.assertEqual(len(response.data['results']), 2)
        self.assertIsNotNone(response.data['next'])

    def test_filter_tasks_by_status(self):

        Task.objects.create(
            title='Pending Task',
            status='pending',
            assigned_to=self.nada
        )

        Task.objects.create(
            title='Completed Task',
            status='completed',
            assigned_to=self.nada
        )

        self.client.force_authenticate(user=self.nada)

        response = self.client.get(
            '/api/tasks/?status=completed'
        )

        self.assertEqual(response.data['count'], 1)
        self.assertEqual(
            response.data['results'][0]['status'],
            'completed'
        )


    def test_user_cannot_assign_task_to_another_users_project(self):

        from .models import Project

        other_project = Project.objects.create(
            name='Mohamed Project',
            description='Private project',
            manager=self.mohamed
        )

        self.client.force_authenticate(user=self.nada)

        response = self.client.post(
            '/api/tasks/',
            {
                'title': 'Unauthorized Task',
                'description': 'Testing project ownership',
                'status': 'pending',
                'project': other_project.id
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)

        self.assertIn(
            'You can only assign tasks to your own projects.',
            str(response.data)
        )

    def test_unauthenticated_user_cannot_access_tasks(self):
        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, 403)

    def test_authenticated_user_can_access_tasks(self):
        self.client.force_authenticate(user=self.nada)

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, 200)

    def test_user_cannot_see_another_users_tasks(self):
        self.client.force_authenticate(user=self.nada)

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.data['count'], 0)

    def test_user_cannot_access_another_users_task_details(self):
        self.client.force_authenticate(user=self.nada)

        response = self.client.get(
            f'/api/tasks/{self.mohamed_task.id}/'
        )

        self.assertEqual(response.status_code, 404)
