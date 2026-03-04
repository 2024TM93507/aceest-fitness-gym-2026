"""
Swagger documentation configuration for ACEest Fitness & Gym API
"""

from flasgger import Swagger

swagger_config = {
    "headers": [
    ],
    "specs": [
        {
            "endpoint": 'apispec_1',
            "route": '/apispec_1.json',
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/docs/"
}

swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "ACEest Fitness & Gym API",
        "description": "A comprehensive fitness and gym management system API",
        "contact": {
            "responsibleOrganization": "ACEest Fitness & Gym",
            "responsibleDeveloper": "DevOps Team",
        },
        "version": "1.0.0"
    },
    "host": "localhost:5002",
    "basePath": "/",
    "schemes": [
        "http",
        "https"
    ],
    "operationId": "get_mydata"
}

def init_swagger(app):
    """Initialize Swagger documentation for the Flask app"""
    return Swagger(app, config=swagger_config, template=swagger_template)