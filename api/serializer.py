from rest_framework import serializers
from .models import EmployeeInfo, Department,CustomUser,Skill


class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ('name', 'email', 'password')
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        return CustomUser.objects.create_user(**validated_data)
        
        

# serializers.py
class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ['skill_name', 'proficiency']

class EmployeeSerializer(serializers.ModelSerializer):
    skills = SkillSerializer(many=True)

    class Meta:
        model = EmployeeInfo
        fields = ['id', 'name', 'email', 'position', 'department', 'salary', 'joined_at', 'skills']
    
    def validate_department(self, value):
        """
        Verify the department exists
        """
        if not Department.objects.filter(pk=value.pk).exists():
            raise serializers.ValidationError("This department does not exist")
        return value

    def create(self, validated_data):
        """
        Create employee with skills in one operation
        """
        skills_data = validated_data.pop('skills')  # Extract skills data first
        employee = EmployeeInfo.objects.create(**validated_data)  # Create employee
        
        # Create associated skills
        for skill_data in skills_data:
            Skill.objects.create(employee=employee, **skill_data)
        
        return employee

    def update(self, instance, validated_data):
        """
        Update employee and handle skills
        """
        skills_data = validated_data.pop('skills', None)
        
        # Update employee fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        # Handle skills update if provided
        if skills_data is not None:
            # Delete existing skills
            instance.skills.all().delete()
            # Create new skills
            for skill_data in skills_data:
                Skill.objects.create(employee=instance, **skill_data)
        
        return instance

class DepartSerializer(serializers.ModelSerializer):
    manager = serializers.PrimaryKeyRelatedField(
        queryset=EmployeeInfo.objects.all(),
        required=False,
        allow_null=True
    )
    employees = EmployeeSerializer(many=True, read_only=True)
    
    class Meta:
        model = Department
        fields = '__all__'