from flask import Blueprint

bp = Blueprint(
    'step1',
    __name__,
    static_folder='static',
    template_folder='templates'
)