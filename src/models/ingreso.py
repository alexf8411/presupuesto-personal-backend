from src.models.user import db
from datetime import datetime

class Ingreso(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    id_usuario = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    id_categoria = db.Column(db.Integer, db.ForeignKey('categoria.id'), nullable=False)
    monto = db.Column(db.Float, nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    descripcion = db.Column(db.String(200))
    tipo_quincena = db.Column(db.String(10), nullable=False)  # 'primera', 'segunda'

    def __repr__(self):
        return f'<Ingreso {self.monto}>'

    def to_dict(self):
        return {
            'id': self.id,
            'id_usuario': self.id_usuario,
            'id_categoria': self.id_categoria,
            'monto': self.monto,
            'fecha': self.fecha.isoformat() if self.fecha else None,
            'descripcion': self.descripcion,
            'tipo_quincena': self.tipo_quincena
        }

