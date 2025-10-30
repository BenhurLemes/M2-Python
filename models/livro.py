from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class Livro:
    """Representa um livro no sistema da biblioteca.
    
    Attributes:
        titulo: Título do livro
        primeiro_autor: Nome do primeiro autor
        ano_publicacao: Ano de publicação
        exemplares_total: Número total de exemplares
        exemplares_disponiveis: Número de exemplares disponíveis
    """
    
    titulo: str
    primeiro_autor: str
    ano_publicacao: int
    exemplares_total: int
    exemplares_disponiveis: int
    
    def __post_init__(self) -> None:
        """Valida os dados do livro após inicialização."""
        if self.ano_publicacao < 0:
            raise ValueError("Ano de publicação não pode ser negativo")
        if self.exemplares_total < 0:
            raise ValueError("Número de exemplares não pode ser negativo")
        if self.exemplares_disponiveis < 0:
            raise ValueError("Número de exemplares disponíveis não pode ser negativo")
        if self.exemplares_disponiveis > self.exemplares_total:
            raise ValueError("Exemplares disponíveis não podem ser maior que o total")
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte o livro para dicionário.
        
        Returns:
            Dicionário com os dados do livro
        """
        return {
            'titulo': self.titulo,
            'primeiro_autor': self.primeiro_autor,
            'ano_publicacao': self.ano_publicacao,
            'exemplares_total': self.exemplares_total,
            'exemplares_disponiveis': self.exemplares_disponiveis
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Livro':
        """Cria um livro a partir de um dicionário.
        
        Args:
            data: Dicionário com os dados do livro
            
        Returns:
            Instância de Livro
        """
        return cls(
            titulo=data['titulo'],
            primeiro_autor=data['primeiro_autor'],
            ano_publicacao=data['ano_publicacao'],
            exemplares_total=data['exemplares_total'],
            exemplares_disponiveis=data['exemplares_disponiveis']
        )
    
    def esta_disponivel(self) -> bool:
        """Verifica se há exemplares disponíveis.
        
        Returns:
            True se há exemplares disponíveis, False caso contrário
        """
        return self.exemplares_disponiveis > 0