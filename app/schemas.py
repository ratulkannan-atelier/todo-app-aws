from marshmallow import Schema, fields, ValidationError, validates


class TodoSchema(Schema):
    """Schema for serializing/deserializing Todo objects"""

    id = fields.Integer(dump_only=True)
    title = fields.String(required=True, validate=lambda x: len(x) > 0 and len(x) <= 200)
    description = fields.String(allow_none=True)
    completed = fields.Boolean(missing=False)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class CreateTodoSchema(Schema):
    """Schema for validating TODO creation requests"""

    title = fields.String(
        required=True,
        validate=lambda x: len(x) > 0 and len(x) <= 200,
        error_messages={
            'required': 'Title is required',
            'null': 'Title cannot be null',
        }
    )
    description = fields.String(allow_none=True)
    completed = fields.Boolean(missing=False)

    @validates('title')
    def validate_title(self, value):
        """Validate title field"""
        if not value or not value.strip():
            raise ValidationError('Title cannot be empty')
        if len(value) > 200:
            raise ValidationError('Title cannot exceed 200 characters')


class UpdateTodoSchema(Schema):
    """Schema for validating TODO update requests"""

    title = fields.String(
        allow_none=True,
        validate=lambda x: len(x) > 0 and len(x) <= 200 if x else True,
    )
    description = fields.String(allow_none=True)
    completed = fields.Boolean(allow_none=True)

    @validates('title')
    def validate_title(self, value):
        """Validate title field if provided"""
        if value is not None:
            if not value or not value.strip():
                raise ValidationError('Title cannot be empty')
            if len(value) > 200:
                raise ValidationError('Title cannot exceed 200 characters')


def validate_request_json(data, schema_class):
    """
    Validate request JSON data against a schema.

    Args:
        data: The data to validate
        schema_class: The marshmallow schema class to use

    Returns:
        tuple: (is_valid, result_or_errors)
               - If valid: (True, validated_data)
               - If invalid: (False, error_dict)
    """
    schema = schema_class()

    try:
        result = schema.load(data)
        return True, result
    except ValidationError as err:
        return False, err.messages
