from typing import List, Optional, Dict, Any
from models.usuario import Usuario
from storage.file_manager import FileManager


class UsuarioService:
    """Serviço para gerenciamento de usuários.
    
    Attributes:
        file_manager: Gerenciador de arquivos para persistência
        usuarios: Lista de usuários em memória
    """
    
    def __init__(self, file_manager: FileManager) -> None:
        """Inicializa o serviço de usuários.
        
        Args:
            file_manager: Gerenciador de arquivos para persistência
        """
        self.file_manager = file_manager
        self.usuarios: List[Usuario] = []
        self.carregar_dados()
    
    def carregar_dados(self) -> None:
        """Carrega os usuários do arquivo de persistência."""
        dados = self.file_manager.carregar_dados('usuarios')
        self.usuarios = [Usuario.from_dict(usuario_data) for usuario_data in dados]
    
    def salvar_dados(self) -> None:
        """Salva os usuários no arquivo de persistência."""
        dados = [usuario.to_dict() for usuario in self.usuarios]
        self.file_manager.salvar_dados('usuarios', dados)
    
    def cadastrar_usuario(self, nome: str, cpf: str) -> Usuario:
        """Cadastra um novo usuário no sistema.
        
        Args:
            nome: Nome completo do usuário
            cpf: CPF do usuário
            
        Returns:
            Usuário cadastrado
            
        Raises:
            ValueError: Se os dados forem inválidos ou CPF já estiver cadastrado
        """
        # Validações
        if not nome.strip():
            raise ValueError("Nome não pode ser vazio")
        
        # Verifica se usuário já existe
        usuario_existente = self.buscar_usuario_por_cpf(cpf)
        if usuario_existente:
            raise ValueError(f"Usuário com CPF {cpf} já está cadastrado")
        
        # Cria novo usuário
        novo_usuario = Usuario(nome=nome, cpf=cpf)
        self.usuarios.append(novo_usuario)
        self.salvar_dados()
        return novo_usuario
    
    def buscar_usuario_por_cpf(self, cpf: str) -> Optional[Usuario]:
        """Busca um usuário pelo CPF.
        
        Args:
            cpf: CPF do usuário a buscar
            
        Returns:
            Usuário encontrado ou None se não encontrado
        """
        for usuario in self.usuarios:
            if usuario.cpf == cpf:
                return usuario
        return None
    
    def buscar_usuarios_por_nome(self, nome: str) -> List[Usuario]:
        """Busca usuários por nome (busca parcial).
        
        Args:
            nome: Nome ou parte do nome a buscar
            
        Returns:
            Lista de usuários que contém o termo no nome
        """
        return [usuario for usuario in self.usuarios 
                if nome.lower() in usuario.nome.lower()]
    
    def listar_todos_usuarios(self) -> List[Usuario]:
        """Retorna todos os usuários cadastrados.
        
        Returns:
            Lista de todos os usuários
        """
        return self.usuarios.copy()