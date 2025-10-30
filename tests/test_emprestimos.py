import pytest
import tempfile
from datetime import datetime, timedelta
from services.livro_service import LivroService
from services.usuario_service import UsuarioService
from services.emprestimo_service import EmprestimoService
from storage.file_manager import FileManager


class TestEmprestimoService:
    """Testes para o serviço de empréstimos."""
    
    @pytest.fixture
    def file_manager(self):
        """Fixture para criar um FileManager temporário."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield FileManager(temp_dir)
    
    @pytest.fixture
    def livro_service(self, file_manager):
        """Fixture para criar um LivroService."""
        return LivroService(file_manager)
    
    @pytest.fixture
    def usuario_service(self, file_manager):
        """Fixture para criar um UsuarioService."""
        return UsuarioService(file_manager)
    
    @pytest.fixture
    def emprestimo_service(self, file_manager, livro_service, usuario_service):
        """Fixture para criar um EmprestimoService."""
        return EmprestimoService(file_manager, livro_service, usuario_service)
    
    @pytest.fixture
    def setup_dados(self, livro_service, usuario_service):
        """Fixture para configurar dados de teste."""
        # Cadastra usuários
        usuario1 = usuario_service.cadastrar_usuario("João Silva", "123.456.789-00")
        usuario2 = usuario_service.cadastrar_usuario("Maria Santos", "111.222.333-44")
        
        # Cadastra livros
        livro1 = livro_service.cadastrar_livro("Dom Casmurro", "Machado de Assis", 1899, 3)
        livro2 = livro_service.cadastrar_livro("O Cortiço", "Aluísio Azevedo", 1890, 1)
        livro3 = livro_service.cadastrar_livro("Memórias Póstumas", "Machado de Assis", 1881, 2)
        
        return {
            'usuario1': usuario1,
            'usuario2': usuario2,
            'livro1': livro1,
            'livro2': livro2,
            'livro3': livro3
        }
    
    def test_realizar_emprestimo_valido(self, emprestimo_service, setup_dados):
        """Testa realização de empréstimo válido."""
        usuario = setup_dados['usuario1']
        livro = setup_dados['livro1']
        
        emprestimo = emprestimo_service.realizar_emprestimo(usuario.cpf, livro.titulo)
        
        assert emprestimo.cpf_usuario == usuario.cpf
        assert emprestimo.titulo_livro == livro.titulo
        assert emprestimo.devolvido == False
        
        # Verifica se a disponibilidade do livro foi atualizada
        livro_atualizado = emprestimo_service.livro_service.buscar_livro_por_titulo(livro.titulo)
        assert livro_atualizado.exemplares_disponiveis == livro.exemplares_total - 1
    
    def test_realizar_emprestimo_usuario_inexistente(self, emprestimo_service, setup_dados):
        """Testa empréstimo com usuário inexistente."""
        livro = setup_dados['livro1']
        
        with pytest.raises(ValueError, match="Usuário com CPF 000.000.000-00 não encontrado"):
            emprestimo_service.realizar_emprestimo("000.000.000-00", livro.titulo)
    
    def test_realizar_emprestimo_livro_inexistente(self, emprestimo_service, setup_dados):
        """Testa empréstimo com livro inexistente."""
        usuario = setup_dados['usuario1']
        
        with pytest.raises(ValueError, match="Livro 'Livro Inexistente' não encontrado"):
            emprestimo_service.realizar_emprestimo(usuario.cpf, "Livro Inexistente")
    
    def test_realizar_emprestimo_livro_indisponivel(self, emprestimo_service, setup_dados):
        """Testa empréstimo com livro indisponível."""
        usuario1 = setup_dados['usuario1']
        usuario2 = setup_dados['usuario2']
        livro = setup_dados['livro2']  # Apenas 1 exemplar
        
        # Primeiro empréstimo (deve funcionar)
        emprestimo_service.realizar_emprestimo(usuario1.cpf, livro.titulo)
        
        # Segundo empréstimo (deve falhar)
        with pytest.raises(ValueError, match=f"Livro '{livro.titulo}' não está disponível"):
            emprestimo_service.realizar_emprestimo(usuario2.cpf, livro.titulo)
    
    def test_realizar_emprestimo_duplicado(self, emprestimo_service, setup_dados):
        """Testa empréstimo duplicado do mesmo livro para o mesmo usuário."""
        usuario = setup_dados['usuario1']
        livro = setup_dados['livro1']
        
        # Primeiro empréstimo
        emprestimo_service.realizar_emprestimo(usuario.cpf, livro.titulo)
        
        # Segundo empréstimo do mesmo livro
        with pytest.raises(ValueError, match="Usuário já possui empréstimo ativo deste livro"):
            emprestimo_service.realizar_emprestimo(usuario.cpf, livro.titulo)
    
    def test_realizar_devolucao_valida(self, emprestimo_service, setup_dados):
        """Testa realização de devolução válida."""
        usuario = setup_dados['usuario1']
        livro = setup_dados['livro1']
        
        # Realiza empréstimo
        emprestimo = emprestimo_service.realizar_emprestimo(usuario.cpf, livro.titulo)
        
        # Realiza devolução
        emprestimo_devolvido = emprestimo_service.realizar_devolucao(usuario.cpf, livro.titulo)
        
        assert emprestimo_devolvido.devolvido == True
        
        # Verifica se a disponibilidade do livro foi restaurada
        livro_atualizado = emprestimo_service.livro_service.buscar_livro_por_titulo(livro.titulo)
        assert livro_atualizado.exemplares_disponiveis == livro.exemplares_total
    
    def test_realizar_devolucao_emprestimo_inexistente(self, emprestimo_service, setup_dados):
        """Testa devolução de empréstimo inexistente."""
        usuario = setup_dados['usuario1']
        livro = setup_dados['livro1']
        
        with pytest.raises(ValueError, match="Empréstimo não encontrado ou já devolvido"):
            emprestimo_service.realizar_devolucao(usuario.cpf, livro.titulo)
    
    def test_buscar_emprestimos_ativos_usuario(self, emprestimo_service, setup_dados):
        """Testa busca de empréstimos ativos de usuário."""
        usuario1 = setup_dados['usuario1']
        usuario2 = setup_dados['usuario2']
        livro1 = setup_dados['livro1']
        livro2 = setup_dados['livro2']
        
        # Realiza alguns empréstimos
        emprestimo_service.realizar_emprestimo(usuario1.cpf, livro1.titulo)
        emprestimo_service.realizar_emprestimo(usuario1.cpf, livro2.titulo)
        emprestimo_service.realizar_emprestimo(usuario2.cpf, livro1.titulo)
        
        # Busca empréstimos ativos do usuário 1
        emprestimos_ativos = emprestimo_service.buscar_emprestimos_ativos_usuario(usuario1.cpf)
        assert len(emprestimos_ativos) == 2
        
        # Busca empréstimos ativos do usuário 2
        emprestimos_ativos2 = emprestimo_service.buscar_emprestimos_ativos_usuario(usuario2.cpf)
        assert len(emprestimos_ativos2) == 1
        
        # Busca empréstimos ativos de usuário sem empréstimos
        emprestimos_vazios = emprestimo_service.buscar_emprestimos_ativos_usuario("000.000.000-00")
        assert len(emprestimos_vazios) == 0
    
    def test_listar_emprestimos_ativos(self, emprestimo_service, setup_dados):
        """Testa listagem de todos os empréstimos ativos."""
        usuario1 = setup_dados['usuario1']
        usuario2 = setup_dados['usuario2']
        livro1 = setup_dados['livro1']
        livro2 = setup_dados['livro2']
        
        # Verifica lista vazia inicial
        assert len(emprestimo_service.listar_emprestimos_ativos()) == 0
        
        # Realiza empréstimos
        emprestimo_service.realizar_emprestimo(usuario1.cpf, livro1.titulo)
        emprestimo_service.realizar_emprestimo(usuario2.cpf, livro2.titulo)
        
        # Verifica lista com empréstimos
        emprestimos_ativos = emprestimo_service.listar_emprestimos_ativos()
        assert len(emprestimos_ativos) == 2
        
        # Realiza uma devolução
        emprestimo_service.realizar_devolucao(usuario1.cpf, livro1.titulo)
        
        # Verifica lista atualizada
        emprestimos_ativos_apos_devolucao = emprestimo_service.listar_emprestimos_ativos()
        assert len(emprestimos_ativos_apos_devolucao) == 1
    
    def test_emprestimo_esta_atrasado(self, emprestimo_service, setup_dados):
        """Testa verificação de empréstimo atrasado."""
        from models.emprestimo import Emprestimo
        
        # Cria um empréstimo com data de devolução no passado
        emprestimo_atrasado = Emprestimo(
            cpf_usuario="123.456.789-00",
            titulo_livro="Dom Casmurro",
            data_emprestimo=datetime.now() - timedelta(days=20),
            data_devolucao=datetime.now() - timedelta(days=6),
            devolvido=False
        )
        
        # Cria um empréstimo com data de devolução no futuro
        emprestimo_no_prazo = Emprestimo(
            cpf_usuario="111.222.333-44",
            titulo_livro="O Cortiço",
            data_emprestimo=datetime.now() - timedelta(days=5),
            data_devolucao=datetime.now() + timedelta(days=9),
            devolvido=False
        )
        
        # Cria um empréstimo já devolvido (não deve estar atrasado)
        emprestimo_devolvido = Emprestimo(
            cpf_usuario="123.456.789-00",
            titulo_livro="Memórias Póstumas",
            data_emprestimo=datetime.now() - timedelta(days=20),
            data_devolucao=datetime.now() - timedelta(days=6),
            devolvido=True
        )
        
        assert emprestimo_atrasado.esta_atrasado() == True
        assert emprestimo_no_prazo.esta_atrasado() == False
        assert emprestimo_devolvido.esta_atrasado() == False