from services.livro_service import LivroService
from services.usuario_service import UsuarioService
from services.emprestimo_service import EmprestimoService
from storage.file_manager import FileManager
from models.livro import Livro
from models.usuario import Usuario
from models.emprestimo import Emprestimo
from datetime import datetime


class BibliotecaSistema:
    """Sistema principal de gestão da biblioteca.
    
    Attributes:
        file_manager: Gerenciador de arquivos
        livro_service: Serviço de livros
        usuario_service: Serviço de usuários
        emprestimo_service: Serviço de empréstimos
    """
    
    def __init__(self) -> None:
        """Inicializa o sistema da biblioteca."""
        self.file_manager = FileManager()
        self.livro_service = LivroService(self.file_manager)
        self.usuario_service = UsuarioService(self.file_manager)
        self.emprestimo_service = EmprestimoService(
            self.file_manager, self.livro_service, self.usuario_service
        )
    
    def menu_principal(self) -> None:
        """Exibe o menu principal do sistema."""
        while True:
            print("\n" + "="*50)
            print("SISTEMA DE GESTÃO DA BIBLIOTECA")
            print("="*50)
            print("1. Gerenciar Livros")
            print("2. Gerenciar Usuários")
            print("3. Gerenciar Empréstimos")
            print("4. Consultas")
            print("0. Sair")
            print("-"*50)
            
            opcao = input("Escolha uma opção: ").strip()
            
            if opcao == "1":
                self.menu_livros()
            elif opcao == "2":
                self.menu_usuarios()
            elif opcao == "3":
                self.menu_emprestimos()
            elif opcao == "4":
                self.menu_consultas()
            elif opcao == "0":
                print("Saindo do sistema...")
                break
            else:
                print("Opção inválida! Tente novamente.")
    
    def menu_livros(self) -> None:
        """Exibe o menu de gerenciamento de livros."""
        while True:
            print("\n" + "-"*30)
            print("GERENCIAMENTO DE LIVROS")
            print("-"*30)
            print("1. Cadastrar Livro")
            print("2. Listar Todos os Livros")
            print("3. Buscar Livro por Título")
            print("4. Buscar Livros por Autor")
            print("0. Voltar")
            
            opcao = input("Escolha uma opção: ").strip()
            
            if opcao == "1":
                self.cadastrar_livro()
            elif opcao == "2":
                self.listar_livros()
            elif opcao == "3":
                self.buscar_livro_titulo()
            elif opcao == "4":
                self.buscar_livros_autor()
            elif opcao == "0":
                break
            else:
                print("Opção inválida!")
    
    def cadastrar_livro(self) -> None:
        """Interface para cadastrar um novo livro."""
        try:
            print("\n--- CADASTRAR LIVRO ---")
            titulo = input("Título: ").strip()
            autor = input("Primeiro autor: ").strip()
            ano = int(input("Ano de publicação: "))
            exemplares = int(input("Número de exemplares: "))
            
            livro = self.livro_service.cadastrar_livro(titulo, autor, ano, exemplares)
            print(f"✓ Livro '{livro.titulo}' cadastrado com sucesso!")
            
        except ValueError as e:
            print(f"✗ Erro: {e}")
        except Exception as e:
            print(f"✗ Erro inesperado: {e}")
    
    def listar_livros(self) -> None:
        """Lista todos os livros cadastrados."""
        livros = self.livro_service.listar_todos_livros()
        if not livros:
            print("Nenhum livro cadastrado.")
            return
        
        print(f"\n--- TODOS OS LIVROS ({len(livros)} encontrados) ---")
        for i, livro in enumerate(livros, 1):
            status = "Disponível" if livro.esta_disponivel() else "Indisponível"
            print(f"{i}. '{livro.titulo}' - {livro.primeiro_autor} ({livro.ano_publicacao})")
            print(f"   Exemplares: {livro.exemplares_disponiveis}/{livro.exemplares_total} - {status}")
    
    def buscar_livro_titulo(self) -> None:
        """Busca livro por título exato."""
        titulo = input("\nTítulo do livro: ").strip()
        livro = self.livro_service.buscar_livro_por_titulo(titulo)
        
        if livro:
            status = "Disponível" if livro.esta_disponivel() else "Indisponível"
            print(f"\n✓ Livro encontrado:")
            print(f"   Título: {livro.titulo}")
            print(f"   Autor: {livro.primeiro_autor}")
            print(f"   Ano: {livro.ano_publicacao}")
            print(f"   Exemplares: {livro.exemplares_disponiveis}/{livro.exemplares_total}")
            print(f"   Status: {status}")
        else:
            print("✗ Livro não encontrado.")
    
    def buscar_livros_autor(self) -> None:
        """Busca livros por autor."""
        autor = input("\nNome do autor: ").strip()
        livros = self.livro_service.buscar_livros_por_autor(autor)
        
        if livros:
            print(f"\n--- LIVROS DE '{autor}' ({len(livros)} encontrados) ---")
            for i, livro in enumerate(livros, 1):
                status = "Disponível" if livro.esta_disponivel() else "Indisponível"
                print(f"{i}. '{livro.titulo}' ({livro.ano_publicacao}) - {status}")
        else:
            print("✗ Nenhum livro encontrado para este autor.")
    
    def menu_usuarios(self) -> None:
        """Exibe o menu de gerenciamento de usuários."""
        while True:
            print("\n" + "-"*30)
            print("GERENCIAMENTO DE USUÁRIOS")
            print("-"*30)
            print("1. Cadastrar Usuário")
            print("2. Listar Todos os Usuários")
            print("3. Buscar Usuário por CPF")
            print("4. Buscar Usuários por Nome")
            print("0. Voltar")
            
            opcao = input("Escolha uma opção: ").strip()
            
            if opcao == "1":
                self.cadastrar_usuario()
            elif opcao == "2":
                self.listar_usuarios()
            elif opcao == "3":
                self.buscar_usuario_cpf()
            elif opcao == "4":
                self.buscar_usuarios_nome()
            elif opcao == "0":
                break
            else:
                print("Opção inválida!")
    
    def cadastrar_usuario(self) -> None:
        """Interface para cadastrar um novo usuário."""
        try:
            print("\n--- CADASTRAR USUÁRIO ---")
            nome = input("Nome completo: ").strip()
            cpf = input("CPF (XXX.XXX.XXX-XX): ").strip()
            
            usuario = self.usuario_service.cadastrar_usuario(nome, cpf)
            print(f"✓ Usuário '{usuario.nome}' cadastrado com sucesso!")
            
        except ValueError as e:
            print(f"✗ Erro: {e}")
        except Exception as e:
            print(f"✗ Erro inesperado: {e}")
    
    def listar_usuarios(self) -> None:
        """Lista todos os usuários cadastrados."""
        usuarios = self.usuario_service.listar_todos_usuarios()
        if not usuarios:
            print("Nenhum usuário cadastrado.")
            return
        
        print(f"\n--- TODOS OS USUÁRIOS ({len(usuarios)} encontrados) ---")
        for i, usuario in enumerate(usuarios, 1):
            print(f"{i}. {usuario.nome} - CPF: {usuario.cpf}")
    
    def buscar_usuario_cpf(self) -> None:
        """Busca usuário por CPF."""
        cpf = input("\nCPF do usuário (XXX.XXX.XXX-XX): ").strip()
        usuario = self.usuario_service.buscar_usuario_por_cpf(cpf)
        
        if usuario:
            print(f"\n✓ Usuário encontrado:")
            print(f"   Nome: {usuario.nome}")
            print(f"   CPF: {usuario.cpf}")
        else:
            print("✗ Usuário não encontrado.")
    
    def buscar_usuarios_nome(self) -> None:
        """Busca usuários por nome."""
        nome = input("\nNome do usuário: ").strip()
        usuarios = self.usuario_service.buscar_usuarios_por_nome(nome)
        
        if usuarios:
            print(f"\n--- USUÁRIOS COM '{nome}' NO NOME ({len(usuarios)} encontrados) ---")
            for i, usuario in enumerate(usuarios, 1):
                print(f"{i}. {usuario.nome} - CPF: {usuario.cpf}")
        else:
            print("✗ Nenhum usuário encontrado com este nome.")
    
    def menu_emprestimos(self) -> None:
        """Exibe o menu de gerenciamento de empréstimos."""
        while True:
            print("\n" + "-"*30)
            print("GERENCIAMENTO DE EMPRÉSTIMOS")
            print("-"*30)
            print("1. Realizar Empréstimo")
            print("2. Realizar Devolução")
            print("3. Listar Empréstimos Ativos")
            print("4. Listar Empréstimos Atrasados")
            print("0. Voltar")
            
            opcao = input("Escolha uma opção: ").strip()
            
            if opcao == "1":
                self.realizar_emprestimo()
            elif opcao == "2":
                self.realizar_devolucao()
            elif opcao == "3":
                self.listar_emprestimos_ativos()
            elif opcao == "4":
                self.listar_emprestimos_atrasados()
            elif opcao == "0":
                break
            else:
                print("Opção inválida!")
    
    def realizar_emprestimo(self) -> None:
        """Interface para realizar um empréstimo."""
        try:
            print("\n--- REALIZAR EMPRÉSTIMO ---")
            cpf = input("CPF do usuário: ").strip()
            titulo = input("Título do livro: ").strip()
            
            emprestimo = self.emprestimo_service.realizar_emprestimo(cpf, titulo)
            print(f"✓ Empréstimo realizado com sucesso!")
            print(f"   Data de devolução: {emprestimo.data_devolucao.strftime('%d/%m/%Y')}")
            
        except ValueError as e:
            print(f"✗ Erro: {e}")
        except Exception as e:
            print(f"✗ Erro inesperado: {e}")
    
    def realizar_devolucao(self) -> None:
        """Interface para realizar uma devolução."""
        try:
            print("\n--- REALIZAR DEVOLUÇÃO ---")
            cpf = input("CPF do usuário: ").strip()
            titulo = input("Título do livro: ").strip()
            
            emprestimo = self.emprestimo_service.realizar_devolucao(cpf, titulo)
            print(f"✓ Devolução realizada com sucesso!")
            
            if emprestimo.esta_atrasado():
                print("   ⚠️  Este empréstimo estava atrasado!")
                
        except ValueError as e:
            print(f"✗ Erro: {e}")
        except Exception as e:
            print(f"✗ Erro inesperado: {e}")
    
    def listar_emprestimos_ativos(self) -> None:
        """Lista todos os empréstimos ativos."""
        emprestimos = self.emprestimo_service.listar_emprestimos_ativos()
        if not emprestimos:
            print("Nenhum empréstimo ativo.")
            return
        
        print(f"\n--- EMPRÉSTIMOS ATIVOS ({len(emprestimos)} encontrados) ---")
        for i, emp in enumerate(emprestimos, 1):
            usuario = self.usuario_service.buscar_usuario_por_cpf(emp.cpf_usuario)
            nome_usuario = usuario.nome if usuario else "Usuário não encontrado"
            status = "ATRASADO" if emp.esta_atrasado() else "No prazo"
            
            print(f"{i}. Livro: '{emp.titulo_livro}'")
            print(f"   Usuário: {nome_usuario} ({emp.cpf_usuario})")
            print(f"   Data empréstimo: {emp.data_emprestimo.strftime('%d/%m/%Y')}")
            print(f"   Data devolução: {emp.data_devolucao.strftime('%d/%m/%Y')}")
            print(f"   Status: {status}")
    
    def listar_emprestimos_atrasados(self) -> None:
        """Lista todos os empréstimos atrasados."""
        emprestimos = self.emprestimo_service.listar_emprestimos_atrasados()
        if not emprestimos:
            print("Nenhum empréstimo atrasado.")
            return
        
        print(f"\n--- EMPRÉSTIMOS ATRASADOS ({len(emprestimos)} encontrados) ---")
        for i, emp in enumerate(emprestimos, 1):
            usuario = self.usuario_service.buscar_usuario_por_cpf(emp.cpf_usuario)
            nome_usuario = usuario.nome if usuario else "Usuário não encontrado"
            dias_atraso = (datetime.now() - emp.data_devolucao).days
            
            print(f"{i}. Livro: '{emp.titulo_livro}'")
            print(f"   Usuário: {nome_usuario} ({emp.cpf_usuario})")
            print(f"   Data devolução: {emp.data_devolucao.strftime('%d/%m/%Y')}")
            print(f"   Dias de atraso: {dias_atraso}")
    
    def menu_consultas(self) -> None:
        """Exibe o menu de consultas."""
        while True:
            print("\n" + "-"*30)
            print("CONSULTAS")
            print("-"*30)
            print("1. Consultar Empréstimos de Usuário")
            print("2. Buscar Livros por Título Parcial")
            print("0. Voltar")
            
            opcao = input("Escolha uma opção: ").strip()
            
            if opcao == "1":
                self.consultar_emprestimos_usuario()
            elif opcao == "2":
                self.buscar_livros_titulo_parcial()
            elif opcao == "0":
                break
            else:
                print("Opção inválida!")
    
    def consultar_emprestimos_usuario(self) -> None:
        """Consulta empréstimos de um usuário específico."""
        cpf = input("\nCPF do usuário: ").strip()
        
        # Verifica se usuário existe
        usuario = self.usuario_service.buscar_usuario_por_cpf(cpf)
        if not usuario:
            print("✗ Usuário não encontrado.")
            return
        
        emprestimos = self.emprestimo_service.buscar_todos_emprestimos_usuario(cpf)
        if not emprestimos:
            print(f"✗ Nenhum empréstimo encontrado para {usuario.nome}.")
            return
        
        ativos = [emp for emp in emprestimos if not emp.devolvido]
        historico = [emp for emp in emprestimos if emp.devolvido]
        
        print(f"\n--- EMPRÉSTIMOS DE {usuario.nome.upper()} ---")
        
        if ativos:
            print(f"\nEMPRÉSTIMOS ATIVOS ({len(ativos)}):")
            for i, emp in enumerate(ativos, 1):
                status = "ATRASADO" if emp.esta_atrasado() else "No prazo"
                print(f"{i}. '{emp.titulo_livro}'")
                print(f"   Data: {emp.data_emprestimo.strftime('%d/%m/%Y')}")
                print(f"   Devolução: {emp.data_devolucao.strftime('%d/%m/%Y')}")
                print(f"   Status: {status}")
        
        if historico:
            print(f"\nHISTÓRICO ({len(historico)}):")
            for i, emp in enumerate(historico, 1):
                print(f"{i}. '{emp.titulo_livro}'")
                print(f"   Data: {emp.data_emprestimo.strftime('%d/%m/%Y')}")
                print(f"   Devolvido em: {emp.data_devolucao.strftime('%d/%m/%Y')}")
    
    def buscar_livros_titulo_parcial(self) -> None:
        """Busca livros por título parcial."""
        titulo_parcial = input("\nTermo de busca no título: ").strip()
        livros = self.livro_service.buscar_livros_por_titulo_parcial(titulo_parcial)
        
        if livros:
            print(f"\n--- LIVROS COM '{titulo_parcial}' NO TÍTULO ({len(livros)} encontrados) ---")
            for i, livro in enumerate(livros, 1):
                status = "Disponível" if livro.esta_disponivel() else "Indisponível"
                print(f"{i}. '{livro.titulo}' - {livro.primeiro_autor} ({livro.ano_publicacao})")
                print(f"   Exemplares: {livro.exemplares_disponiveis}/{livro.exemplares_total} - {status}")
        else:
            print("✗ Nenhum livro encontrado com este termo no título.")


def main():
    """Função principal que inicia o sistema."""
    sistema = BibliotecaSistema()
    sistema.menu_principal()


if __name__ == "__main__":
    main()