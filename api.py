import psycopg
import sqlite3
from fastapi import APIRouter, Query
import sistema_crud.produtos as produtos
from pydantic import BaseModel, Field
from typing import Annotated
from fastapi import FastAPI, Path, HTTPException
from decimal import Decimal


router_produtos = APIRouter(prefix="/produtos", tags=["Produtos"])

app = FastAPI()

class EntradaCriarProdutoPostgres(BaseModel):
    nome: str = Field(min_length=1, max_length=50)
    preco: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    estoque: int = Field(default=0, ge=0)

class SaidaCriarProdutoPostgres(BaseModel):
    sucesso: bool
    mensagem: str | None = None
    erro: str | None = None

@router_produtos.post("/postgres/criar_produto", response_model=SaidaCriarProdutoPostgres, status_code=201,
                      responses={201: {"description": "Produto cadastrado com sucesso."},
                                 422: {"description": "Dados de entrada inválidos."},
                                 500: {"description": "Erro interno do servidor."}})
def criar_produto_postgres_api(dados: EntradaCriarProdutoPostgres):

    nome = dados.nome

    preco = dados.preco

    estoque = dados.estoque

    retorno = produtos.criar_produto_postgres(nome, preco, estoque)

    if retorno["sucesso"] is False:
        if retorno["erro"] == "Erro ao cadastrar produto no banco de dados.":
            raise HTTPException(
                status_code=500,
                detail=retorno["erro"]
            )
        if retorno["erro"] in ("O nome do produto deve ser uma string.", "O nome do produto não pode estar vazio.",
            "O preço do produto deve ser um número.", "O preço do produto não pode ser um valor booleano.",
            "O preço do produto deve ser maior que zero.", "O estoque do produto deve ser um número inteiro.",
            "O estoque do produto não pode ser um valor booleano.", "O estoque do produto não pode ser negativo.",):
            raise HTTPException(
                status_code=422,
                detail=retorno["erro"]
            )

        raise HTTPException(
            status_code=500,
            detail="Erro no servidor."
        )

    return retorno




@router_produtos.patch("/postgres/{produto_id}/desativar")
def desativar_produto_postgres(produto_id: int = Path(gt=0)):

    resultado = produtos.remover_produto_ativo_postgres(produto_id)

    if resultado.get("erro") == "O produto não foi encontrado.":
        raise HTTPException(
            status_code=404,
            detail=resultado["erro"]
        )

    if resultado.get("erro") == "O produto já está inativo.":
        raise HTTPException(
            status_code=409,
            detail=resultado["erro"]
        )

    if resultado.get("erro") == "Erro no banco.":
        raise HTTPException(
            status_code=500,
            detail=resultado["erro"]
        )

    if resultado.get("erro") == "O produto não pôde ser desativado por erro no banco.":
        raise HTTPException(
            status_code=500,
            detail=resultado["erro"]
        )

    if resultado["sucesso"] is False:
        raise HTTPException(
            status_code=500,
            detail=resultado.get("erro", "Erro interno inesperado.")
        )

    return resultado

class ProdutoPostgresSaida(BaseModel):
    id: int
    nome: str
    preco: float
    estoque: int
    ativo: bool

@router_produtos.get("/postgres", response_model=list[ProdutoPostgresSaida],
responses={500: {"description": "Erro interno ao consultar produtos no PostgreSQL."}})
def listar_produtos_postgres_api():

    try:

        resultado = produtos.listar_produtos_postgres()

        return resultado

    except psycopg.Error:
        raise HTTPException(
            status_code=500,
            detail="Erro interno ao consultar produtos no PostgreSQL."
        )

class AtualizarPrecoEntrada(BaseModel):
    novo_preco: float = Field(gt=0, le=1_000_000, strict=True)

class AtualizarPrecoSaida(BaseModel):
    sucesso: bool
    produto_id: int
    novo_preco: float
    preco_antigo: float
    data_hora: str


@app.patch("/produtos/{produto_id}/preco", response_model=AtualizarPrecoSaida,
           responses={
               404: {"description": "Produto não encontrado."},
               409: {"description": "O novo preço não deve ser igual ao preço antigo."},
               500: {"description": "Erro interno ao atualizar o preço do produto."}
           }
           )

def atualizar_preco(
        produto_id: Annotated[int, Path(gt=0)],
        entrada: AtualizarPrecoEntrada):

    resultado = produtos.atualizar_preco_produto(produto_id, novo_preco= entrada.novo_preco)


    if resultado["sucesso"] is False and resultado["erro"] == "Produto não encontrado.":

        raise HTTPException(

            status_code= 404,
            detail= "Produto não encontrado."

        )

    if resultado["sucesso"] is False and resultado["erro"] == "O novo preço não deve ser igual ao preço antigo.":

        raise HTTPException(

            status_code= 409,
            detail= "O novo preço não deve ser igual ao preço antigo."
        )


    if resultado["sucesso"] is False and resultado["erro"] == "Não foi possível atualizar o preço por erro no banco.":

        raise HTTPException(

            status_code=500,
            detail="Não foi possível atualizar o preço por erro no banco."

        )


    if resultado["sucesso"] is False and resultado["erro"] == "O preço não pôde ser alterado.":

        raise HTTPException(

            status_code=500,
            detail="O preço não pôde ser alterado."

        )


    return resultado




class CriarProdutoEntrada(BaseModel):
    nome: str = Field(min_length=3)
    preco: float = Field(gt=0, le=1_000_000, strict=True)
    estoque: int = Field(ge=0, strict=True)


class CriarProdutoSaida(BaseModel):
    sucesso: bool
    produto_id: int
    nome: str
    preco: float
    estoque: int


@app.post("/produtos", response_model=CriarProdutoSaida, status_code=201, responses={
    409: {"description": "Já existe um produto com esse nome."},
    500: {"description": "Não foi possível cadastrar este produto por erro no banco."}
})

def criar_produto(entrada: CriarProdutoEntrada):

    resultado = produtos.cadastrar_produto(nome=entrada.nome, preco=entrada.preco, estoque=entrada.estoque)


    if resultado["sucesso"] is False and resultado ["erro"] == "Já existe um produto com esse nome.":

        raise HTTPException(
            status_code=409,
            detail="Já existe um produto com esse nome."

        )


    if resultado["sucesso"] is False and resultado["erro"] == "Não foi possível cadastrar o produto por erro no banco.":

        raise HTTPException(

            status_code=500,
            detail="Não foi possível cadastrar o produto por erro no banco."

        )


    if resultado["sucesso"] is False and resultado["erro"]  == "O nome deve ser um texto.":

        raise HTTPException(

            status_code=422,
            detail="O nome deve ser um texto."

        )


    if resultado["sucesso"] is False and resultado["erro"] == "Nome inválido.":

        raise HTTPException(

            status_code=422,
            detail="Nome inválido."

        )


    if resultado["sucesso"] is False and resultado["erro"] == "O nome deve ter pelo menos 3 caracteres.":

        raise HTTPException(

            status_code=422,
            detail="O nome deve ter pelo menos 3 caracteres."

        )


    if resultado["sucesso"] is False and resultado["erro"] == "O preço deve ser inteiro ou decimal.":

        raise HTTPException(

            status_code=422,
            detail="O preço deve ser inteiro ou decimal."

        )


    if resultado["sucesso"] is False and resultado["erro"] == "O preço deve ser maior que zero.":

        raise HTTPException(

            status_code=422,
            detail="O preço deve ser maior que zero."

        )


    if resultado["sucesso"] is False and resultado["erro"] == "O preço não pode ser maior que 1.000.000.":

        raise HTTPException(

            status_code=422,
            detail="O preço não pode ser maior que 1.000.000."

        )


    if resultado["sucesso"] is False and resultado["erro"] == "O estoque deve ser um número inteiro.":

        raise HTTPException(

            status_code=422,
            detail="O estoque deve ser um número inteiro."

        )

    if resultado["sucesso"] is False and resultado["erro"] == "O estoque não pode ser negativo.":

        raise HTTPException(

            status_code=422,
            detail="O estoque não pode ser negativo."

        )


    return resultado











@app.get("/")
def inicio():

    return {
        "mensagem": "API funcionando"
    }






@router_produtos.get("/{produto_id}/historico_precos", responses={
    404: {"description": "Produto não encontrado."},
    500: {"description": "Erro interno ao consultar o histórico de preços."}
})
def historico_precos_api(produto_id:  int = Path(gt=0)):

    resultado = produtos.consultar_historico_de_precos_dos_produtos(produto_id)


    if resultado["sucesso"] is False and resultado["erro"] == "Produto não encontrado.":

        raise HTTPException(
            status_code=404,
            detail= "Produto não encontrado."
        )


    if resultado["sucesso"] is False and resultado["erro"] == "Erro no banco.":

        raise HTTPException(
            status_code=500,
            detail= "Erro no banco."
        )


    return resultado











class ProdutoSaida(BaseModel):
    produto_id: int
    nome: str



@router_produtos.get("/{produto_id}", response_model=ProdutoSaida, responses={
    404: {"description": "Produto não encontrado."},
    500: {"description": "Erro interno no banco de dados."}
})
def buscar_produto(produto_id: int = Path(gt=0)):


    conexao = None



    try:

        conexao = produtos.conectar_banco()

        cursor = conexao.cursor()

        produto_encontrado = cursor.execute("""SELECT id, nome
                                                   FROM produtos
                                                   WHERE id = ?
                                                   """, (produto_id,)).fetchone()

        if produto_encontrado is None:
            raise HTTPException(
                status_code=404,
                detail="Produto não encontrado."
            )

        return {
            "produto_id": produto_encontrado[0],
            "nome": produto_encontrado[1]
        }



    except sqlite3.Error:
        raise HTTPException(
            status_code=500,
            detail="Erro interno no banco de dados."
        )


    finally:
        if conexao is not None:
            conexao.close()







class ProdutoEntrada(BaseModel):
    nome: str
    preco: float = Field(gt=0)
    estoque: int = Field(ge=0)


class ProdutoCadastroSaida(BaseModel):
    sucesso: bool
    produto_id: int
    nome: str
    preco: float
    estoque: int


@router_produtos.post("", status_code=201, response_model=ProdutoCadastroSaida, responses={
    409: {"description": "Já existe um produto com esse nome."},
    500: {"description": "Erro interno ao cadastrar produto."}
})

def cadastrar_produto_api(dados: ProdutoEntrada):

    nome = dados.nome

    preco = dados.preco

    estoque = dados.estoque


    resultado = produtos.cadastrar_produto(nome, preco, estoque)


    if resultado["sucesso"] is False and resultado["erro"] == "Já existe um produto com esse nome.":
        raise HTTPException(
            status_code=409,
            detail="Já existe um produto com esse nome."
        )


    if resultado["sucesso"] is False and resultado["erro"] in ("O nome deve ser um texto.", "Nome inválido.",
                                                               "O nome deve ter pelo menos 3 caracteres.",
                                                               "O preço deve ser inteiro ou decimal.",
                                                               "O preço deve ser maior que zero.",
                                                               "O preço não pode ser maior que 1.000.000.",
                                                               "O estoque deve ser um número inteiro.",
                                                               "O estoque não pode ser negativo.",):
        raise HTTPException(

            status_code=422,
            detail=resultado["erro"]

        )

    if resultado["sucesso"] is False and resultado["erro"] == "Não foi possível cadastrar o produto por erro no banco.":
        raise HTTPException(
            status_code=500,
            detail="Erro interno no banco de dados."
        )

    if resultado["sucesso"] is False:
        raise HTTPException(
            status_code=500,
            detail="Erro interno ao cadastrar produto."
        )

    return resultado




class AtualizarPrecoEntrada(BaseModel):
    novo_preco: float = Field(gt=0)


class AtualizarPrecoSaida(BaseModel):
    sucesso: bool
    produto_id: int
    preco_antigo: float
    novo_preco: float
    data_hora: str

@app.patch("/produtos/{produto_id}/preco", response_model=AtualizarPrecoSaida)
def atualizar_preco_api(dados: AtualizarPrecoEntrada, produto_id: int = Path(gt=0)):

    novo_preco = dados.novo_preco

    resultado = produtos.atualizar_preco_produto(produto_id, novo_preco)


    if resultado["sucesso"] is False and resultado["erro"] == "Produto não encontrado.":
        raise HTTPException(
            status_code=404,
            detail="Produto não encontrado."
        )


    if resultado["sucesso"] is False and resultado["erro"] == "Não foi possível atualizar o preço por erro no banco.":
        raise HTTPException(
            status_code=500,
            detail="Erro no banco."
        )



    return resultado





class RemoverProdutoSaida(BaseModel):
    sucesso: bool
    produto_id: int
    nome: str



@router_produtos.delete("/{produto_id}", response_model=RemoverProdutoSaida, responses={
    404: {"description": "Produto não encontrado."},
    409: {"description": "Produto já está inativo."},
    500: {"description": "Erro interno ao desativar produto."}
})

def remover_produto_api(produto_id: Annotated[int, Path(gt=0)]):

    resultado = produtos.remover_produto_ativo(produto_id)

    if resultado["sucesso"] is False and resultado["erro"] == "O produto não foi encontrado.":
        raise HTTPException(

            status_code=404,
            detail="O produto não foi encontrado."

        )


    if resultado["sucesso"] is False and resultado["erro"] == "O produto já está inativo.":
        raise HTTPException(

            status_code=409,
            detail="O produto já está inativo."

        )


    if resultado["sucesso"] is False:
        raise HTTPException(

            status_code=500,
            detail="Erro interno ao desativar produto."

        )


    return resultado








class AtualizarProdutoEntrada(BaseModel):
    novo_nome: str | None = None
    novo_preco: float | None = Field(default=None, gt=0)
    novo_estoque: int | None = Field(default=None, ge=0)


class AtualizarProdutoSaida(BaseModel):
    sucesso: bool
    produto_id: int
    novo_nome: str
    novo_preco: float
    novo_estoque: int


@router_produtos.patch("/{produto_id}", response_model=AtualizarProdutoSaida, responses={
    400: {"description": "Nenhum campo informado para atualização."},
    404: {"description": "Produto não encontrado."},
    500: {"description": "Erro interno ao atualizar produto."}
})
def atualizar_produto_api(produto_id: Annotated[int, Path(gt=0)], dados: AtualizarProdutoEntrada):

    campos_atualizados = dados.model_dump(exclude_unset=True)


    if campos_atualizados == {}:
        raise HTTPException(

            status_code=400,
            detail="Nenhum campo informado para atualização."

        )

    if any(valor is None for valor in campos_atualizados.values()):
        raise HTTPException(

            status_code=422,
            detail="Os campos enviados para atualização não podem ser nulos."

        )

    novo_nome = None

    novo_preco = None

    novo_estoque = None


    if "novo_nome" in campos_atualizados:
        novo_nome = campos_atualizados["novo_nome"]

    if "novo_preco" in campos_atualizados:
        novo_preco = campos_atualizados["novo_preco"]

    if "novo_estoque" in campos_atualizados:
        novo_estoque = campos_atualizados["novo_estoque"]


    conexao = None

    try:

        conexao = produtos.conectar_banco()

        cursor = conexao.cursor()


        produto_atual = cursor.execute("""SELECT nome, preco, estoque
                                              FROM produtos
                                              WHERE id = ?
                                              """, (produto_id,)).fetchone()


        if produto_atual is None:
            raise HTTPException(

                status_code=404,
                detail="Produto não encontrado."

            )


        if novo_estoque is None:
            novo_estoque = produto_atual["estoque"]


        if novo_nome is None:
            novo_nome = produto_atual["nome"]


        if novo_preco is None:
            novo_preco = produto_atual["preco"]



    except sqlite3.Error:
        raise HTTPException(

            status_code=500,
            detail="Erro no servidor."
        )

    finally:
        if conexao is not None:
            conexao.close()




    resultado = produtos.atualizar_produto(produto_id, novo_nome, novo_preco, novo_estoque)

    if resultado["sucesso"] is True:
        return resultado


    if resultado["sucesso"] is False and resultado["erro"] == "Erro no banco.":
        raise HTTPException(

        status_code=500,
        detail="Erro no servidor."

    )


    if resultado["sucesso"] is False and resultado["erro"] in ("Preço inválido.",
                                                               "O nome do produto não pode ficar vazio.",):

        raise HTTPException(

            status_code=422,
            detail=resultado["erro"],
        )



    raise HTTPException(

            status_code=500,
            detail="Erro interno ao atualizar produto."

        )




class SubstituirProdutoEntrada(BaseModel):
    novo_nome: str
    novo_preco: float = Field(gt=0)
    novo_estoque: int = Field(ge=0)


@router_produtos.put("/{produto_id}", response_model=AtualizarProdutoSaida, responses={
    404: {"description": "Produto não encontrado."},
    500: {"description": "Erro interno ao atualizar produto."}
})
def substituir_produto_api(produto_id: Annotated[int, Path(gt=0)], dados: SubstituirProdutoEntrada):

    novo_nome = dados.novo_nome

    novo_preco = dados.novo_preco

    novo_estoque = dados.novo_estoque

    resultado = produtos.atualizar_produto(produto_id, novo_nome, novo_preco, novo_estoque)


    if resultado["sucesso"] is True:
        return resultado


    if resultado["sucesso"] is False and resultado["erro"] == "Produto não encontrado no sistema.":
        raise HTTPException(

            status_code=404,
            detail="Produto não encontrado."

        )


    if resultado["erro"] in ("O nome do produto não pode ficar vazio.", "Preço inválido.",):
        raise HTTPException(

            status_code=422,
            detail=resultado["erro"],

        )


    raise HTTPException(

        status_code=500,
        detail="Erro interno ao atualizar produto."

    )



class ProdutoListagemSaida(BaseModel):
    id: int
    nome: str
    preco: float
    estoque: int


@router_produtos.get("", responses={
    500: {"description": "Erro interno ao listar produtos."}
}, response_model=list[ProdutoListagemSaida])
def listar_produtos_api(nome: str | None = Query(default=None, max_length=50, min_length=2,
                        description="Pesquisa produtos pelo nome, ignorando maiúsculas e minúsculas."),
                        preco_maximo: float | None = Query(default=None, gt=0,
                        description="Filtra produtos pelo preço máximo."),
                        limite: int = Query(default=10, ge=1, le=100,
                        description="Quantidade máxima de produtos por página."),
                        offset: int = Query(default=0, ge=0,
                        description="Quantidade de produtos que serão ignorados antes da listagem.")):

    try:
        if nome is not None:
            nome = nome.strip()

            if nome == "":
                return []

        resultado = produtos.listar_produtos(preco_maximo=preco_maximo, nome=nome, limite=limite, offset=offset)



        return resultado

    except sqlite3.Error:
        raise HTTPException(

            status_code=500,
            detail="Erro interno ao listar produtos."

        )







@router_produtos.get("/exemplo/status")
def exemplo_produtos():

    return {"mensagem": "Router funcionando!"}


app.include_router(router_produtos)