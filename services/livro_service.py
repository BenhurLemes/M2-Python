from typing import List, Optional, Dict, Any
from models.livro import Livro
from storage.file_manager import FileManager


class LivroService:
    """Serviço para gerenciamento de livros.
    
    Attributes:
        file_manager: Gerenciador de arquivos para persistência
        livros: Lista de livros em memória
    """
    
    def __init__(self, file_manager: FileManager) -> None:
        """Inicializa o serviço de livros.
        
        Args:
            file_manager: Gerenciador de arquivos para persistência
        """
        self.file_manager = file_manager
        self.livros: List[Livro] = []
        self.carregar_dados()
    
    def carregar_dados(self) -> None:
        """Carrega os livros do arquivo de persistência."""
        dados = self.file_manager.carregar_dados('livros')
        self.livros = [Livro.from_dict(livro_data) for livro_data in dados]
    
    def salvar_dados(self) -> None:
        """Salva os livros no arquivo de persistência."""
        dados = [livro.to_dict() for livro in self.livros]
        self.file_manager.salvar_dados('livros', dados)
    
    def cadastrar_livro(self, titulo: str, primeiro_autor: str, 
                       ano_publicacao: int, exemplares_total: int) -> Livro:
        """Cadastra um novo livro no sistema.
        
        Args:
            titulo: Título do livro
            primeiro_autor: Nome do primeiro autor
            ano_publicacao: Ano de publicação
            exemplares_total: Número total de exemplares
            
        Returns:
            Livro cadastrado
            
        Raises:
            ValueError: Se os dados forem inválidos
        """
        # Validações
        if not titulo.strip():
            raise ValueError("Título não pode ser vazio")
        if not primeiro_autor.strip():
            raise ValueError("Autor não pode ser vazio")
        if ano_publicacao < 0:
            raise ValueError("Ano de publicação não pode ser negativo")
        if exemplares_total <= 0:
            raise ValueError("Número de exemplares deve ser positivo")
        
        # Verifica se livro já existe
        livro_existente = self.buscar_livro_por_titulo(titulo)
        if livro_existente:
            raise ValueError(f"Livro '{titulo}' já está cadastrado")
        
        # Cria novo livro
        novo_livro = Livro(
            titulo=titulo,
            primeiro_autor=primeiro_autor,
            ano_publicacao=ano_publicacao,
            exemplares_total=exemplares_total,
            exemplares_disponiveis=exemplares_total
        )
        
        self.livros.append(novo_livro)
        self.salvar_dados()
        return novo_livro
    
    def buscar_livro_por_titulo(self, titulo: str) -> Optional[Livro]:
        """Busca um livro pelo título exato.
        
        Args:
            titulo: Título do livro a buscar
            
        Returns:
            Livro encontrado ou None se não encontrado
        """
        for livro in self.livros:
            if livro.titulo.lower() == titulo.lower():
                return livro
        return None
    
    def buscar_livros_por_autor(self, autor: str) -> List[Livro]:
        """Busca livros por autor (busca parcial).
        
        Args:
            autor: Nome do autor a buscar
            
        Returns:
            Lista de livros do autor
        """
        return [livro for livro in self.livros 
                if autor.lower() in livro.primeiro_autor.lower()]
    
    def buscar_livros_por_titulo_parcial(self, titulo_parcial: str) -> List[Livro]:
        """Busca livros por título parcial.
        
        Args:
            titulo_parcial: Parte do título a buscar
            
        Returns:
            Lista de livros que contém o termo no título
        """
        if not titulo_parcial.strip():
            return self.livros.copy()
        
        titulo_parcial_lower = titulo_parcial.lower().strip()
        return [livro for livro in self.livros 
                if titulo_parcial_lower in livro.titulo.lower()]
    
    def listar_todos_livros(self) -> List[Livro]:
        """Retorna todos os livros cadastrados.
        
        Returns:
            Lista de todos os livros
        """
        return self.livros.copy()
    
    def atualizar_exemplares_disponiveis(self, titulo: str, 
                                       quantidade: int) -> None:
        """Atualiza a quantidade de exemplares disponíveis de um livro.
        
        Args:
            titulo: Título do livro
            quantidade: Nova quantidade de exemplares disponíveis
            
        Raises:
            ValueError: Se livro não for encontrado ou quantidade for inválida
        """
        livro = self.buscar_livro_por_titulo(titulo)
        if not livro:
            raise ValueError(f"Livro '{titulo}' não encontrado")
        
        if quantidade < 0 or quantidade > livro.exemplares_total:
            raise ValueError("Quantidade de exemplares disponíveis inválida")
        
        livro.exemplares_disponiveis = quantidade
        self.salvar_dados()