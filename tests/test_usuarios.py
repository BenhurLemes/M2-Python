import pytest
import tempfile
from models.usuario import Usuario
from services.usuario_service import UsuarioService
from storage.file_manager import FileManager


class TestUsuario:
    """Testes para a classe Usuario."""
    
    def test_usuario_creation_valid(self):
        """Testa criação de usuário com dados válidos."""
        usuario = Usuario("João Silva", "123.456.789-00")
        assert usuario.nome == "João Silva"
        assert usuario.cpf == "123.456.789-00"
    
    def test_usuario_creation_nome_vazio(self):
        """Testa criação de usuário com nome vazio."""
        with pytest.raises(ValueError, match="Nome não pode ser vazio"):
            Usuario("", "123.456.789-00")
    
    def test_usuario_creation_cpf_invalido(self):
        """Testa criação de usuário com CPF inválido."""
        with pytest.raises(ValueError, match="CPF inválido"):
            Usuario("João Silva", "12345678900")  # CPF sem formatação
    
    def test_usuario_validar_cpf(self):
        """Testa validação de CPF."""
        assert Usuario.validar_cpf("123.456.789-00") == True
        assert Usuario.validar_cpf("12345678900") == False
        assert Usuario.validar_cpf("123.456.789") == False
        assert Usuario.validar_cpf("") == False
    
    def test_usuario_to_dict(self):
        """Testa conversão para dicionário."""
        usuario = Usuario("João Silva", "123.456.789-00")
        usuario_dict = usuario.to_dict()
        
        expected = {
            'nome': 'João Silva',
            'cpf': '123.456.789-00'
        }
        assert usuario_dict == expected
    
    def test_usuario_from_dict(self):
        """Testa criação a partir de dicionário."""
        data = {
            'nome': 'João Silva',
            'cpf': '123.456.789-00'
        }
        usuario = Usuario.from_dict(data)
        
        assert usuario.nome == "João Silva"
        assert usuario.cpf == "123.456.789-00"


class TestUsuarioService:
    """Testes para o serviço de usuários."""
    
    @pytest.fixture
    def file_manager(self):
        """Fixture para criar um FileManager temporário."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield FileManager(temp_dir)
    
    @pytest.fixture
    def usuario_service(self, file_manager):
        """Fixture para criar um UsuarioService."""
        return UsuarioService(file_manager)
    
    def test_cadastrar_usuario_valido(self, usuario_service):
        """Testa cadastro de usuário válido."""
        usuario = usuario_service.cadastrar_usuario("João Silva", "123.456.789-00")
        
        assert usuario.nome == "João Silva"
        assert usuario.cpf == "123.456.789-00"
        
        # Verifica se foi salvo na lista
        assert len(usuario_service.usuarios) == 1
        assert usuario_service.usuarios[0] == usuario
    
    def test_cadastrar_usuario_nome_vazio(self, usuario_service):
        """Testa cadastro de usuário com nome vazio."""
        with pytest.raises(ValueError, match="Nome não pode ser vazio"):
            usuario_service.cadastrar_usuario("", "123.456.789-00")
    
    def test_cadastrar_usuario_cpf_duplicado(self, usuario_service):
        """Testa cadastro de usuário com CPF duplicado."""
        usuario_service.cadastrar_usuario("João Silva", "123.456.789-00")
        
        with pytest.raises(ValueError, match="Usuário com CPF 123.456.789-00 já está cadastrado"):
            usuario_service.cadastrar_usuario("Maria Santos", "123.456.789-00")
    
    def test_buscar_usuario_por_cpf(self, usuario_service):
        """Testa busca de usuário por CPF."""
        usuario_service.cadastrar_usuario("João Silva", "123.456.789-00")
        
        usuario_encontrado = usuario_service.buscar_usuario_por_cpf("123.456.789-00")
        assert usuario_encontrado is not None
        assert usuario_encontrado.nome == "João Silva"
        
        usuario_nao_encontrado = usuario_service.buscar_usuario_por_cpf("000.000.000-00")
        assert usuario_nao_encontrado is None
    
    def test_buscar_usuarios_por_nome(self, usuario_service):
        """Testa busca de usuários por nome."""
        usuario_service.cadastrar_usuario("João Silva", "123.456.789-00")
        usuario_service.cadastrar_usuario("Maria Santos", "111.222.333-44")
        usuario_service.cadastrar_usuario("João Pereira", "555.666.777-88")
        
        usuarios_joao = usuario_service.buscar_usuarios_por_nome("João")
        assert len(usuarios_joao) == 2
        
        usuarios_maria = usuario_service.buscar_usuarios_por_nome("Maria")
        assert len(usuarios_maria) == 1
        
        usuarios_inexistente = usuario_service.buscar_usuarios_por_nome("Pedro")
        assert len(usuarios_inexistente) == 0
    
    def test_listar_todos_usuarios(self, usuario_service):
        """Testa listagem de todos os usuários."""
        assert len(usuario_service.listar_todos_usuarios()) == 0
        
        usuario_service.cadastrar_usuario("João Silva", "123.456.789-00")
        usuario_service.cadastrar_usuario("Maria Santos", "111.222.333-44")
        
        usuarios = usuario_service.listar_todos_usuarios()
        assert len(usuarios) == 2