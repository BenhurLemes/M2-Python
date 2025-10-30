import pytest
import os
import tempfile
from models.livro import Livro
from services.livro_service import LivroService
from storage.file_manager import FileManager


class TestLivro:
    """Testes para a classe Livro."""
    
    def test_livro_creation_valid(self):
        """Testa criação de livro com dados válidos."""
        livro = Livro("Dom Casmurro", "Machado de Assis", 1899, 5, 5)
        assert livro.titulo == "Dom Casmurro"
        assert livro.primeiro_autor == "Machado de Assis"
        assert livro.ano_publicacao == 1899
        assert livro.exemplares_total == 5
        assert livro.exemplares_disponiveis == 5
    
    def test_livro_creation_invalid_ano(self):
        """Testa criação de livro com ano negativo."""
        with pytest.raises(ValueError, match="Ano de publicação não pode ser negativo"):
            Livro("Teste", "Autor", -1, 5, 5)
    
    def test_livro_creation_invalid_exemplares(self):
        """Testa criação de livro com exemplares negativos."""
        with pytest.raises(ValueError, match="Número de exemplares não pode ser negativo"):
            Livro("Teste", "Autor", 2000, -1, 5)
    
    def test_livro_esta_disponivel(self):
        """Testa verificação de disponibilidade."""
        livro_disponivel = Livro("Livro 1", "Autor", 2000, 5, 3)
        livro_indisponivel = Livro("Livro 2", "Autor", 2000, 5, 0)
        
        assert livro_disponivel.esta_disponivel() == True
        assert livro_indisponivel.esta_disponivel() == False
    
    def test_livro_to_dict(self):
        """Testa conversão para dicionário."""
        livro = Livro("Dom Casmurro", "Machado de Assis", 1899, 5, 3)
        livro_dict = livro.to_dict()
        
        expected = {
            'titulo': 'Dom Casmurro',
            'primeiro_autor': 'Machado de Assis',
            'ano_publicacao': 1899,
            'exemplares_total': 5,
            'exemplares_disponiveis': 3
        }
        assert livro_dict == expected
    
    def test_livro_from_dict(self):
        """Testa criação a partir de dicionário."""
        data = {
            'titulo': 'Dom Casmurro',
            'primeiro_autor': 'Machado de Assis',
            'ano_publicacao': 1899,
            'exemplares_total': 5,
            'exemplares_disponiveis': 3
        }
        livro = Livro.from_dict(data)
        
        assert livro.titulo == "Dom Casmurro"
        assert livro.primeiro_autor == "Machado de Assis"
        assert livro.ano_publicacao == 1899
        assert livro.exemplares_total == 5
        assert livro.exemplares_disponiveis == 3


class TestLivroService:
    """Testes para o serviço de livros."""
    
    @pytest.fixture
    def file_manager(self):
        """Fixture para criar um FileManager temporário."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield FileManager(temp_dir)
    
    @pytest.fixture
    def livro_service(self, file_manager):
        """Fixture para criar um LivroService."""
        return LivroService(file_manager)
    
    def test_cadastrar_livro_valido(self, livro_service):
        """Testa cadastro de livro válido."""
        livro = livro_service.cadastrar_livro(
            "Dom Casmurro", "Machado de Assis", 1899, 5
        )
        
        assert livro.titulo == "Dom Casmurro"
        assert livro.primeiro_autor == "Machado de Assis"
        assert livro.ano_publicacao == 1899
        assert livro.exemplares_total == 5
        assert livro.exemplares_disponiveis == 5
        
        # Verifica se foi salvo na lista
        assert len(livro_service.livros) == 1
        assert livro_service.livros[0] == livro
    
    def test_cadastrar_livro_titulo_vazio(self, livro_service):
        """Testa cadastro de livro com título vazio."""
        with pytest.raises(ValueError, match="Título não pode ser vazio"):
            livro_service.cadastrar_livro("", "Autor", 2000, 5)
    
    def test_cadastrar_livro_autor_vazio(self, livro_service):
        """Testa cadastro de livro com autor vazio."""
        with pytest.raises(ValueError, match="Autor não pode ser vazio"):
            livro_service.cadastrar_livro("Título", "", 2000, 5)
    
    def test_cadastrar_livro_ano_negativo(self, livro_service):
        """Testa cadastro de livro com ano negativo."""
        with pytest.raises(ValueError, match="Ano de publicação não pode ser negativo"):
            livro_service.cadastrar_livro("Título", "Autor", -1, 5)
    
    def test_cadastrar_livro_exemplares_negativos(self, livro_service):
        """Testa cadastro de livro com exemplares negativos."""
        with pytest.raises(ValueError, match="Número de exemplares deve ser positivo"):
            livro_service.cadastrar_livro("Título", "Autor", 2000, 0)
    
    def test_cadastrar_livro_duplicado(self, livro_service):
        """Testa cadastro de livro duplicado."""
        livro_service.cadastrar_livro("Dom Casmurro", "Machado de Assis", 1899, 5)
        
        with pytest.raises(ValueError, match="Livro 'Dom Casmurro' já está cadastrado"):
            livro_service.cadastrar_livro("Dom Casmurro", "Outro Autor", 2000, 3)
    
    def test_buscar_livro_por_titulo(self, livro_service):
        """Testa busca de livro por título."""
        livro_service.cadastrar_livro("Dom Casmurro", "Machado de Assis", 1899, 5)
        
        livro_encontrado = livro_service.buscar_livro_por_titulo("Dom Casmurro")
        assert livro_encontrado is not None
        assert livro_encontrado.titulo == "Dom Casmurro"
        
        livro_nao_encontrado = livro_service.buscar_livro_por_titulo("Livro Inexistente")
        assert livro_nao_encontrado is None
    
    def test_buscar_livros_por_autor(self, livro_service):
        """Testa busca de livros por autor."""
        livro_service.cadastrar_livro("Dom Casmurro", "Machado de Assis", 1899, 5)
        livro_service.cadastrar_livro("Memórias Póstumas", "Machado de Assis", 1881, 3)
        livro_service.cadastrar_livro("O Cortiço", "Aluísio Azevedo", 1890, 2)
        
        livros_machado = livro_service.buscar_livros_por_autor("Machado")
        assert len(livros_machado) == 2
        
        livros_aluisio = livro_service.buscar_livros_por_autor("Azevedo")
        assert len(livros_aluisio) == 1
        
        livros_inexistente = livro_service.buscar_livros_por_autor("Inexistente")
        assert len(livros_inexistente) == 0
    
    def test_buscar_livros_por_titulo_parcial(self, livro_service):
        """Testa busca de livros por título parcial."""
        livro_service.cadastrar_livro("Dom Casmurro", "Machado de Assis", 1899, 5)
        livro_service.cadastrar_livro("O Cortiço", "Aluísio Azevedo", 1890, 2)

        livros_dom = livro_service.buscar_livros_por_titulo_parcial("Dom")
        assert len(livros_dom) == 1
        assert livros_dom[0].titulo == "Dom Casmurro"

        # Mudar para busca mais específica
        livros_cortico = livro_service.buscar_livros_por_titulo_parcial("Cortiço")
        assert len(livros_cortico) == 1
        assert livros_cortico[0].titulo == "O Cortiço"
    
    def test_listar_todos_livros(self, livro_service):
        """Testa listagem de todos os livros."""
        assert len(livro_service.listar_todos_livros()) == 0
        
        livro_service.cadastrar_livro("Livro 1", "Autor 1", 2000, 5)
        livro_service.cadastrar_livro("Livro 2", "Autor 2", 2001, 3)
        
        livros = livro_service.listar_todos_livros()
        assert len(livros) == 2
    
    def test_atualizar_exemplares_disponiveis(self, livro_service):
        """Testa atualização de exemplares disponíveis."""
        livro_service.cadastrar_livro("Dom Casmurro", "Machado de Assis", 1899, 5)
        
        livro_service.atualizar_exemplares_disponiveis("Dom Casmurro", 3)
        
        livro = livro_service.buscar_livro_por_titulo("Dom Casmurro")
        assert livro.exemplares_disponiveis == 3
    
    def test_atualizar_exemplares_livro_inexistente(self, livro_service):
        """Testa atualização de exemplares para livro inexistente."""
        with pytest.raises(ValueError, match="Livro 'Livro Inexistente' não encontrado"):
            livro_service.atualizar_exemplares_disponiveis("Livro Inexistente", 3)
    
    def test_atualizar_exemplares_quantidade_invalida(self, livro_service):
        """Testa atualização com quantidade inválida."""
        livro_service.cadastrar_livro("Dom Casmurro", "Machado de Assis", 1899, 5)
        
        with pytest.raises(ValueError, match="Quantidade de exemplares disponíveis inválida"):
            livro_service.atualizar_exemplares_disponiveis("Dom Casmurro", 10)
        
        with pytest.raises(ValueError, match="Quantidade de exemplares disponíveis inválida"):
            livro_service.atualizar_exemplares_disponiveis("Dom Casmurro", -1)