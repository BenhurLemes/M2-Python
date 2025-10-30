from typing import List, Optional, Dict, Any
from models.emprestimo import Emprestimo
from models.livro import Livro
from models.usuario import Usuario
from services.livro_service import LivroService
from services.usuario_service import UsuarioService
from storage.file_manager import FileManager


class EmprestimoService:
    """Serviço para gerenciamento de empréstimos.
    
    Attributes:
        file_manager: Gerenciador de arquivos para persistência
        livro_service: Serviço de livros
        usuario_service: Serviço de usuários
        emprestimos: Lista de empréstimos em memória
    """
    
    def __init__(self, file_manager: FileManager, 
                 livro_service: LivroService, 
                 usuario_service: UsuarioService) -> None:
        """Inicializa o serviço de empréstimos.
        
        Args:
            file_manager: Gerenciador de arquivos para persistência
            livro_service: Serviço de livros
            usuario_service: Serviço de usuários
        """
        self.file_manager = file_manager
        self.livro_service = livro_service
        self.usuario_service = usuario_service
        self.emprestimos: List[Emprestimo] = []
        self.carregar_dados()
    
    def carregar_dados(self) -> None:
        """Carrega os empréstimos do arquivo de persistência."""
        dados = self.file_manager.carregar_dados('emprestimos')
        self.emprestimos = [Emprestimo.from_dict(emp_data) for emp_data in dados]
    
    def salvar_dados(self) -> None:
        """Salva os empréstimos no arquivo de persistência."""
        dados = [emprestimo.to_dict() for emprestimo in self.emprestimos]
        self.file_manager.salvar_dados('emprestimos', dados)
    
    def realizar_emprestimo(self, cpf_usuario: str, titulo_livro: str) -> Emprestimo:
        """Realiza o empréstimo de um livro para um usuário.
        
        Args:
            cpf_usuario: CPF do usuário
            titulo_livro: Título do livro
            
        Returns:
            Empréstimo realizado
            
        Raises:
            ValueError: Se usuário ou livro não existirem, ou livro não estiver disponível
        """
        # Verifica se usuário existe
        usuario = self.usuario_service.buscar_usuario_por_cpf(cpf_usuario)
        if not usuario:
            raise ValueError(f"Usuário com CPF {cpf_usuario} não encontrado")
        
        # Verifica se livro existe
        livro = self.livro_service.buscar_livro_por_titulo(titulo_livro)
        if not livro:
            raise ValueError(f"Livro '{titulo_livro}' não encontrado")
        
        # Verifica disponibilidade
        if not livro.esta_disponivel():
            raise ValueError(f"Livro '{titulo_livro}' não está disponível")
        
        # Verifica se usuário já tem empréstimo ativo deste livro
        emprestimos_ativos = self.buscar_emprestimos_ativos_usuario(cpf_usuario)
        for emp in emprestimos_ativos:
            if emp.titulo_livro.lower() == titulo_livro.lower() and not emp.devolvido:
                raise ValueError(f"Usuário já possui empréstimo ativo deste livro")
        
        # Cria empréstimo
        novo_emprestimo = Emprestimo.criar_emprestimo(cpf_usuario, titulo_livro)
        self.emprestimos.append(novo_emprestimo)
        
        # Atualiza disponibilidade do livro
        livro.exemplares_disponiveis -= 1
        self.livro_service.salvar_dados()
        self.salvar_dados()
        
        return novo_emprestimo
    
    def realizar_devolucao(self, cpf_usuario: str, titulo_livro: str) -> Emprestimo:
        """Realiza a devolução de um livro emprestado.
        
        Args:
            cpf_usuario: CPF do usuário
            titulo_livro: Título do livro
            
        Returns:
            Empréstimo atualizado
            
        Raises:
            ValueError: Se empréstimo não for encontrado ou já estiver devolvido
        """
        # Busca empréstimo ativo
        emprestimo = self._buscar_emprestimo_nao_devolvido(cpf_usuario, titulo_livro)
        if not emprestimo:
            raise ValueError(f"Empréstimo não encontrado ou já devolvido")
        
        # Marca como devolvido
        emprestimo.devolvido = True
        
        # Atualiza disponibilidade do livro
        livro = self.livro_service.buscar_livro_por_titulo(titulo_livro)
        if livro:
            livro.exemplares_disponiveis += 1
            self.livro_service.salvar_dados()
        
        self.salvar_dados()
        return emprestimo
    
    def _buscar_emprestimo_nao_devolvido(self, cpf_usuario: str, 
                                       titulo_livro: str) -> Optional[Emprestimo]:
        """Busca empréstimo não devolvido para usuário e livro.
        
        Args:
            cpf_usuario: CPF do usuário
            titulo_livro: Título do livro
            
        Returns:
            Empréstimo encontrado ou None
        """
        for emprestimo in self.emprestimos:
            if (emprestimo.cpf_usuario == cpf_usuario and 
                emprestimo.titulo_livro.lower() == titulo_livro.lower() and 
                not emprestimo.devolvido):
                return emprestimo
        return None
    
    def buscar_emprestimos_ativos_usuario(self, cpf_usuario: str) -> List[Emprestimo]:
        """Busca todos os empréstimos ativos de um usuário.
        
        Args:
            cpf_usuario: CPF do usuário
            
        Returns:
            Lista de empréstimos ativos do usuário
        """
        return [emp for emp in self.emprestimos 
                if emp.cpf_usuario == cpf_usuario and not emp.devolvido]
    
    def buscar_todos_emprestimos_usuario(self, cpf_usuario: str) -> List[Emprestimo]:
        """Busca todos os empréstimos de um usuário (ativos e históricos).
        
        Args:
            cpf_usuario: CPF do usuário
            
        Returns:
            Lista de todos os empréstimos do usuário
        """
        return [emp for emp in self.emprestimos if emp.cpf_usuario == cpf_usuario]
    
    def listar_emprestimos_ativos(self) -> List[Emprestimo]:
        """Lista todos os empréstimos ativos no sistema.
        
        Returns:
            Lista de empréstimos ativos
        """
        return [emp for emp in self.emprestimos if not emp.devolvido]
    
    def listar_emprestimos_atrasados(self) -> List[Emprestimo]:
        """Lista todos os empréstimos atrasados.
        
        Returns:
            Lista de empréstimos atrasados
        """
        return [emp for emp in self.emprestimos if emp.esta_atrasado()]