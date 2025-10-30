import json
import os
from typing import Dict, List, Any


class FileManager:
    """Gerenciador de arquivos para persistência de dados.
    
    Attributes:
        data_dir: Diretório onde os arquivos de dados são armazenados
    """
    
    def __init__(self, data_dir: str = "data") -> None:
        """Inicializa o gerenciador de arquivos.
        
        Args:
            data_dir: Diretório para armazenar os arquivos de dados
        """
        self.data_dir = data_dir
        self._criar_diretorio_se_nao_existir()
    
    def _criar_diretorio_se_nao_existir(self) -> None:
        """Cria o diretório de dados se não existir."""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    def _get_file_path(self, entity_type: str) -> str:
        """Retorna o caminho do arquivo para um tipo de entidade.
        
        Args:
            entity_type: Tipo da entidade (livros, usuarios, emprestimos)
            
        Returns:
            Caminho completo do arquivo
        """
        return os.path.join(self.data_dir, f"{entity_type}.json")
    
    def salvar_dados(self, entity_type: str, dados: List[Dict[str, Any]]) -> None:
        """Salva dados em arquivo JSON.
        
        Args:
            entity_type: Tipo da entidade
            dados: Lista de dicionários com os dados
        """
        file_path = self._get_file_path(entity_type)
        try:
            with open(file_path, 'w', encoding='utf-8') as file:
                json.dump(dados, file, ensure_ascii=False, indent=2)
        except Exception as e:
            raise IOError(f"Erro ao salvar dados em {file_path}: {e}")
    
    def carregar_dados(self, entity_type: str) -> List[Dict[str, Any]]:
        """Carrega dados de arquivo JSON.
        
        Args:
            entity_type: Tipo da entidade
            
        Returns:
            Lista de dicionários com os dados
        """
        file_path = self._get_file_path(entity_type)
        if not os.path.exists(file_path):
            return []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return json.load(file)
        except Exception as e:
            raise IOError(f"Erro ao carregar dados de {file_path}: {e}")