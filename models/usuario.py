from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class Usuario:
    """Representa um usuário no sistema da biblioteca.
    
    Attributes:
        nome: Nome completo do usuário
        cpf: CPF do usuário (formato: XXX.XXX.XXX-XX)
    """
    
    nome: str
    cpf: str
    
    def __post_init__(self) -> None:
        """Valida os dados do usuário após inicialização."""
        if not self.nome.strip():
            raise ValueError("Nome não pode ser vazio")
        if not self.validar_cpf(self.cpf):
            raise ValueError("CPF inválido")
    
    @staticmethod
    def validar_cpf(cpf: str) -> bool:
        """Valida o formato do CPF.
        
        Args:
            cpf: CPF a ser validado
            
        Returns:
            True se o CPF é válido, False caso contrário
        """
        # Implementação simplificada para exemplo
        return len(cpf) == 14 and cpf[3] == '.' and cpf[7] == '.' and cpf[11] == '-'
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte o usuário para dicionário.
        
        Returns:
            Dicionário com os dados do usuário
        """
        return {
            'nome': self.nome,
            'cpf': self.cpf
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Usuario':
        """Cria um usuário a partir de um dicionário.
        
        Args:
            data: Dicionário com os dados do usuário
            
        Returns:
            Instância de Usuario
        """
        return cls(
            nome=data['nome'],
            cpf=data['cpf']
        )