from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from .models import *
from rest_framework_simplejwt.tokens import RefreshToken
from .serializer import *
from django.contrib.auth import authenticate

# ==================== AUTHENTICATION ENDPOINTS ====================

@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):
    """
    Register a new user
    Required fields: name, email, password
    Returns: JWT tokens and user info
    """
    try:
        name = request.data.get('name')
        email = request.data.get('email')
        password = request.data.get('password')

        if not all([name, email, password]):
            return Response(
                {'error': 'All fields are required.'}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        if CustomUser.objects.filter(email=email).exists():
            return Response(
                {'error': 'Email already exists.'}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        user = CustomUser.objects.create_user(
            name=name, 
            email=email, 
            password=password
        )
        refresh = RefreshToken.for_user(user)

        return Response({
            'message': 'User registered successfully.',
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email
            },
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def login_user(request):
    """
    Authenticate user and return JWT tokens
    Required fields: email, password
    Returns: JWT tokens and user info
    """
    try:
        email = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            return Response(
                {'error': 'Both email and password are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = authenticate(request, email=email, password=password)

        if user is None:
            return Response(
                {'error': 'Invalid email or password.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        refresh = RefreshToken.for_user(user)
        return Response({
            'message': 'Login successful.',
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email
            },
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }, status=status.HTTP_200_OK)

    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def refresh_token(request):
    """
    Refresh JWT access token
    Required field: refresh (token)
    Returns: New access token and refresh token
    """
    try:
        refresh_token = request.data.get('refresh')
        
        if not refresh_token:
            return Response(
                {'error': 'Refresh token is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        refresh = RefreshToken(refresh_token)
        new_access_token = str(refresh.access_token)
        
        # Rotate refresh token for security
        new_refresh_token = str(refresh)
        
        return Response({
            'access': new_access_token,
            'refresh': new_refresh_token,
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': 'Invalid refresh token', 'details': str(e)},
            status=status.HTTP_401_UNAUTHORIZED
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def verify_user(request):
    """
    Verify user authentication
    Requires: Valid JWT token in Authorization header
    Returns: User info
    """
    user = request.user
    return Response({
        'success': True,
        'user': {
            'id': user.id,
            'name': user.name,
            'email': user.email
        }
    })


# ==================== EMPLOYEE ENDPOINTS ====================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_employee(request):
    """
    Get all employees
    Requires: Authentication
    Returns: List of all employees
    """
    try:
        employees = EmployeeInfo.objects.all()
        serializer = EmployeeSerializer(employees, many=True)
        return Response(serializer.data)
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_employee(request):
    """
    Create new employee
    Requires: Authentication and employee data
    Returns: Created employee data
    """
    try:
        serializer = EmployeeSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )
        return Response(
            serializer.errors, 
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_employee_by_id(request, id):
    """
    Get employee by ID
    Requires: Authentication and employee ID
    Returns: Employee data
    """
    try: 
        employee = EmployeeInfo.objects.get(pk=id)
        serializer = EmployeeSerializer(employee)
        return Response(serializer.data)
    except EmployeeInfo.DoesNotExist:
        return Response(
            {'message': 'Employee not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_employee(request, id):
    """
    Delete employee by ID
    Requires: Authentication and employee ID
    Returns: Success message
    """
    try:
        employee = EmployeeInfo.objects.get(pk=id)
        employee.delete()
        return Response(
            {'message': 'Employee deleted successfully'}, 
            status=status.HTTP_204_NO_CONTENT
        )
    except EmployeeInfo.DoesNotExist:
        return Response(
            {'error': 'Employee not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_employee(request, id):
    """
    Update employee by ID
    Requires: Authentication, employee ID and update data
    Returns: Updated employee data
    """
    try: 
        employee = EmployeeInfo.objects.get(pk=id)
        serializer = EmployeeSerializer(employee, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(
            serializer.errors, 
            status=status.HTTP_400_BAD_REQUEST
        )
    except EmployeeInfo.DoesNotExist:
        return Response(
            {'error': 'Employee not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# ==================== DEPARTMENT ENDPOINTS ====================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_depart(request):
    data = request.data.copy()
    manager_id = data.get('manager')
    
    # Validate department name first
    depart_name = data.get('departName')
    if not depart_name:
        return Response(
            {'error': 'Department name is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Check if department already exists
    if Department.objects.filter(departName=depart_name).exists():
        return Response(
            {'error': f'Department "{depart_name}" already exists'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Handle manager assignment if provided
    manager = None
    if manager_id:
        try:
            manager = EmployeeInfo.objects.get(pk=manager_id)
            # Verify manager isn't already managing another department
            if hasattr(manager, 'manages_department'):
                return Response(
                    {'error': 'This employee already manages another department'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except EmployeeInfo.DoesNotExist:
            return Response(
                {'error': f'Employee with ID {manager_id} does not exist'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    # Create department
    department = Department.objects.create(
        departName=depart_name,
        manager=manager
    )
    
    # If manager was assigned, verify they belong to this department
    if manager and manager.department != department:
        manager.department = department
        manager.save()
    
    serializer = DepartSerializer(department)
    return Response(serializer.data, status=status.HTTP_201_CREATED)

@api_view(['GET'])
def department_list(request):
    """
    List all departments with their managers and employees
    """
    departments = Department.objects.all().prefetch_related('employees', 'manager')
    serializer = DepartSerializer(departments, many=True)
    return Response(serializer.data)

# views.py
@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_department(request, id):
    try:
        department = Department.objects.get(pk=id)
    except Department.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    
    manager_id = request.data.get('manager')
    
    if manager_id is not None:
        try:
            manager = EmployeeInfo.objects.get(pk=manager_id)
            # Verify employee belongs to this department
            if manager.department != department:
                return Response(
                    {"error": "Manager must be from the same department"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            department.manager = manager
        except EmployeeInfo.DoesNotExist:
            return Response(
                {"error": "Specified employee does not exist"},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    serializer = DepartSerializer(department, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'POST'])
def skill_list_create(request):
    if request.method == 'GET':
        skills = Skill.objects.all()
        serializer = SkillSerializer(data=request.data)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        serializer = SkillSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors,status=status.HTTTP_400_BAD_REQUEST)
    

@api_view(['GET', 'PUT', 'DELETE'])
def skill_detail(request, pk):
    try:
        skill = Skill.objects.get(pk=pk)
    except Skill.DoesNotExist:
        return Response(
            {"error": "Skill not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    # Retrieve a skill (GET)
    if request.method == 'GET':
        serializer = SkillSerializer(skill)
        return Response(serializer.data)

    # Update a skill (PUT)
    elif request.method == 'PUT':
        serializer = SkillSerializer(skill, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # Delete a skill (DELETE)
    elif request.method == 'DELETE':
        skill.delete()
        return Response(
            {"message": "Skill deleted successfully"},
            status=status.HTTP_204_NO_CONTENT
        )