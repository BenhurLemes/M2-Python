from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, Any


@dataclass
class Emprestimo:
    """Representa um empréstimo de livro no sistema.
    
    Attributes:
        cpf_usuario: CPF do usuário que realizou o empréstimo
        titulo_livro: Título do livro emprestado
        data_emprestimo: Data do empréstimo
        data_devolucao: Data prevista para devolução
        devolvido: Indica se o livro foi devolvido
    """
    
    cpf_usuario: str
    titulo_livro: str
    data_emprestimo: datetime
    data_devolucao: datetime
    devolvido: bool = False
    
    def __post_init__(self) -> None:
        """Valida os dados do empréstimo após inicialização."""
        if self.data_devolucao <= self.data_emprestimo:
            raise ValueError("Data de devolução deve ser posterior à data de empréstimo")
    
    @classmethod
    def criar_emprestimo(cls, cpf_usuario: str, titulo_livro: str) -> 'Emprestimo':
        """Cria um novo empréstimo com data atual e devolução em 14 dias.
        
        Args:
            cpf_usuario: CPF do usuário
            titulo_livro: Título do livro
            
        Returns:
            Nova instância de Emprestimo
        """
        data_emprestimo = datetime.now()
        data_devolucao = data_emprestimo + timedelta(days=14)
        
        return cls(
            cpf_usuario=cpf_usuario,
            titulo_livro=titulo_livro,
            data_emprestimo=data_emprestimo,
            data_devolucao=data_devolucao
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte o empréstimo para dicionário.
        
        Returns:
            Dicionário com os dados do empréstimo
        """
        return {
            'cpf_usuario': self.cpf_usuario,
            'titulo_livro': self.titulo_livro,
            'data_emprestimo': self.data_emprestimo.isoformat(),
            'data_devolucao': self.data_devolucao.isoformat(),
            'devolvido': self.devolvido
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Emprestimo':
        """Cria um empréstimo a partir de um dicionário.
        
        Args:
            data: Dicionário com os dados do empréstimo
            
        Returns:
            Instância de Emprestimo
        """
        return cls(
            cpf_usuario=data['cpf_usuario'],
            titulo_livro=data['titulo_livro'],
            data_emprestimo=datetime.fromisoformat(data['data_emprestimo']),
            data_devolucao=datetime.fromisoformat(data['data_devolucao']),
            devolvido=data['devolvido']
        )
    
    def esta_atrasado(self) -> bool:
        """Verifica se o empréstimo está atrasado.
        
        Returns:
            True se está atrasado, False caso contrário
        """
        return datetime.now() > self.data_devolucao and not self.devolvido