// reSA Android Evolved: los pases de los mods de graficos, en el hilo de OpenGL (la cola de render, rqResaPostFx).
//
// Cada pase es un shader de fragmentos del mod dibujado a pantalla completa sobre una copia de la imagen. Al shader se
// le antepone una cabecera con la precision, v_uv y los uniformes que da el juego (ResaGraficosCabecera, para el
// LEEME de los mods). Un shader que no compila se avisa en el log una vez y ese pase deja de dibujarse.
#include <GLES2/gl2.h>
#include <stdio.h>
#include <string.h>

#include <map>
#include <string>

// GL ES 3.0 (los pases solo se dibujan con glBlitFramebuffer, que es de 3.0)
#ifndef GL_DEPTH24_STENCIL8
#define GL_DEPTH24_STENCIL8 0x88F0
#endif
#ifndef GL_DEPTH_STENCIL
#define GL_DEPTH_STENCIL 0x84F9
#endif
#ifndef GL_UNSIGNED_INT_24_8
#define GL_UNSIGNED_INT_24_8 0x84FA
#endif
#ifndef GL_DEPTH_STENCIL_ATTACHMENT
#define GL_DEPTH_STENCIL_ATTACHMENT 0x821A
#endif

#include "../../../upstream/sa_modern/port/linux/renderer/glue/resa_fx.h"

// graficos.cpp: el codigo del shader de un pase (NULL si no hay), y su nombre para el log
const char *ResaGraficosShader(int pase, const char **nombre);

namespace {

const char VERTICES[] = "attribute vec2 a_posicion;\n"
                        "varying vec2 v_uv;\n"
                        "void main()\n"
                        "{\n"
                        "    v_uv = a_posicion * 0.5 + 0.5;\n"
                        "    gl_Position = vec4(a_posicion, 0.0, 1.0);\n"
                        "}\n";

// la extension va antes de cualquier otra cosa del shader: con ella resa_nivel lee un nivel exacto de la imagen (en
// el contexto ES 3 del juego los drivers no suelen darla: entonces es un bias)
const char CABECERA[] = "#ifdef GL_EXT_shader_texture_lod\n"
                        "#extension GL_EXT_shader_texture_lod : enable\n"
                        "#define RESA_LOD 1\n"
                        "#endif\n"
                        "#ifdef GL_FRAGMENT_PRECISION_HIGH\n"
                        "precision highp float;\n"
                        "#else\n"
                        "precision mediump float;\n"
                        "#endif\n"
                        "varying vec2 v_uv;\n"
                        "uniform sampler2D u_escena;\n"
                        "uniform vec2 u_texel;\n"
                        "uniform vec2 u_resolucion;\n"
                        "uniform vec4 u_color1;\n"
                        "uniform vec4 u_color2;\n"
                        "uniform vec4 u_clima;\n"
                        "uniform float u_aspecto;\n"
                        "uniform float u_tiempo;\n"
                        "uniform vec4 u_param;\n"
                        "uniform vec4 u_param2;\n"
                        // la version de esta cabecera: 2 tiene u_mips, u_profundidad y las funciones resa_*
                        "#define RESA_FX 2\n"
                        // mipmaps=1: el ultimo nivel de u_escena, el de 1 pixel (0 sin mipmaps); resa_nivel(uv, n) lee el nivel n
                        "uniform float u_mips;\n"
                        // profundidad=1: la del mundo (1 en el cielo), u_hay_profundidad 1 si se pudo copiar
                        "uniform sampler2D u_profundidad;\n"
                        "uniform float u_hay_profundidad;\n"
                        "uniform vec2 u_planos;\n"   // cerca y lejos de la camara, en metros
                        "uniform vec2 u_ventana;\n"  // tangentes de medio angulo de vision
                        // el nivel n de u_escena (0 la imagen, u_mips la media); sin la extension n es un bias, que solo
                        // equivale al nivel con coordenadas que avanzan un pixel por pixel y fuera de ramas
                        "vec4 resa_nivel(vec2 uv, float n) {\n"
                        "#ifdef RESA_LOD\n"
                        "    return texture2DLodEXT(u_escena, uv, n);\n"
                        "#else\n"
                        "    return texture2D(u_escena, uv, n);\n"
                        "#endif\n"
                        "}\n"
                        "float resa_profundidad(vec2 uv) { return texture2D(u_profundidad, uv).r; }\n"
                        "float resa_cielo(vec2 uv) { return u_hay_profundidad * step(0.999999, resa_profundidad(uv)); }\n"
                        // la distancia a lo largo de la vista, en metros (glFrustum, profundidad de 0 a 1)
                        "float resa_distancia(vec2 uv) {\n"
                        "    float z = resa_profundidad(uv) * 2.0 - 1.0;\n"
                        "    return 2.0 * u_planos.x * u_planos.y / (u_planos.y + u_planos.x - z * (u_planos.y - u_planos.x));\n"
                        "}\n"
                        // la posicion en el espacio de la vista (x derecha, y arriba, z la distancia)
                        "vec3 resa_posicion(vec2 uv) {\n"
                        "    float d = resa_distancia(uv);\n"
                        "    return vec3((uv * 2.0 - 1.0) * u_ventana * d, d);\n"
                        "}\n"
                        "#line 1\n";

struct Programa
{
    GLuint id;
    GLint texel, resolucion, color1, color2, clima, aspecto, tiempo, param, param2;
    GLint mips, hayProf, planos, ventana;
    bool fallo;
};

std::map<int, Programa> programas;
GLuint cuadro, textura, texProf, fbProf;
int texAncho, texAlto, profAncho, profAlto;

GLuint Compilar(GLenum tipo, const char *const *partes, int n, const char *nombre)
{
    GLuint s = glCreateShader(tipo);
    glShaderSource(s, n, partes, NULL);
    glCompileShader(s);
    GLint bien = 0;
    glGetShaderiv(s, GL_COMPILE_STATUS, &bien);
    if (!bien) {
        char log[1024] = "";
        glGetShaderInfoLog(s, sizeof(log), NULL, log);
        fprintf(stderr, "graficos: el shader de %s no compila: %s\n", nombre, log);
        glDeleteShader(s);
        return 0;
    }
    return s;
}

Programa *ElPrograma(int pase)
{
    std::map<int, Programa>::iterator i = programas.find(pase);
    if (i != programas.end())
        return i->second.fallo ? NULL : &i->second;
    Programa &p = programas[pase];
    memset(&p, 0, sizeof(p));
    p.fallo = true;
    const char *nombre = "?";
    const char *codigo = ResaGraficosShader(pase, &nombre);
    if (!codigo)
        return NULL;
    const char *v[] = {VERTICES};
    const char *f[] = {CABECERA, codigo};
    GLuint vs = Compilar(GL_VERTEX_SHADER, v, 1, nombre);
    GLuint fs = vs ? Compilar(GL_FRAGMENT_SHADER, f, 2, nombre) : 0;
    if (!fs) {
        if (vs)
            glDeleteShader(vs);
        return NULL;
    }
    GLuint prog = glCreateProgram();
    glAttachShader(prog, vs);
    glAttachShader(prog, fs);
    glBindAttribLocation(prog, 0, "a_posicion");
    glLinkProgram(prog);
    glDeleteShader(vs);
    glDeleteShader(fs);
    GLint bien = 0;
    glGetProgramiv(prog, GL_LINK_STATUS, &bien);
    if (!bien) {
        char log[1024] = "";
        glGetProgramInfoLog(prog, sizeof(log), NULL, log);
        fprintf(stderr, "graficos: el shader de %s no enlaza: %s\n", nombre, log);
        glDeleteProgram(prog);
        return NULL;
    }
    p.id = prog;
    p.texel = glGetUniformLocation(prog, "u_texel");
    p.resolucion = glGetUniformLocation(prog, "u_resolucion");
    p.color1 = glGetUniformLocation(prog, "u_color1");
    p.color2 = glGetUniformLocation(prog, "u_color2");
    p.clima = glGetUniformLocation(prog, "u_clima");
    p.aspecto = glGetUniformLocation(prog, "u_aspecto");
    p.tiempo = glGetUniformLocation(prog, "u_tiempo");
    p.param = glGetUniformLocation(prog, "u_param");
    p.param2 = glGetUniformLocation(prog, "u_param2");
    p.mips = glGetUniformLocation(prog, "u_mips");
    p.hayProf = glGetUniformLocation(prog, "u_hay_profundidad");
    p.planos = glGetUniformLocation(prog, "u_planos");
    p.ventana = glGetUniformLocation(prog, "u_ventana");
    GLint antes;
    glGetIntegerv(GL_CURRENT_PROGRAM, &antes);
    glUseProgram(prog);
    glUniform1i(glGetUniformLocation(prog, "u_escena"), 0);
    glUniform1i(glGetUniformLocation(prog, "u_profundidad"), 1);
    glUseProgram(antes);
    p.fallo = false;
    fprintf(stderr, "graficos: shader de %s listo\n", nombre);
    return &p;
}

}  // namespace

extern "C" unsigned resa_fx_textura(int ancho, int alto)
{
    GLint activa, antes;
    glGetIntegerv(GL_ACTIVE_TEXTURE, &activa);
    glActiveTexture(GL_TEXTURE0);
    glGetIntegerv(GL_TEXTURE_BINDING_2D, &antes);
    if (!textura)
        glGenTextures(1, &textura);
    if (ancho != texAncho || alto != texAlto) {
        glBindTexture(GL_TEXTURE_2D, textura);
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, ancho, alto, 0, GL_RGBA, GL_UNSIGNED_BYTE, NULL);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
        texAncho = ancho;
        texAlto = alto;
    }
    glBindTexture(GL_TEXTURE_2D, antes);
    glActiveTexture(activa);
    return textura;
}

extern "C" unsigned resa_fx_profundidad(int ancho, int alto, unsigned *framebuffer)
{
    static bool fallo;
    if (fallo)
        return 0;
    if (ancho != profAncho || alto != profAlto) {
        GLint activa, antes, fb;
        glGetIntegerv(GL_ACTIVE_TEXTURE, &activa);
        glActiveTexture(GL_TEXTURE0);
        glGetIntegerv(GL_TEXTURE_BINDING_2D, &antes);
        glGetIntegerv(GL_FRAMEBUFFER_BINDING, &fb);
        if (!texProf) {
            glGenTextures(1, &texProf);
            glGenFramebuffers(1, &fbProf);
        }
        glBindTexture(GL_TEXTURE_2D, texProf);
        glTexImage2D(GL_TEXTURE_2D, 0, GL_DEPTH24_STENCIL8, ancho, alto, 0, GL_DEPTH_STENCIL, GL_UNSIGNED_INT_24_8,
                     NULL);
        // la profundidad no se filtra en GL ES 3.0
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
        glBindFramebuffer(GL_FRAMEBUFFER, fbProf);
        glFramebufferTexture2D(GL_FRAMEBUFFER, GL_DEPTH_STENCIL_ATTACHMENT, GL_TEXTURE_2D, texProf, 0);
        GLenum estado = glCheckFramebufferStatus(GL_FRAMEBUFFER);
        glBindFramebuffer(GL_FRAMEBUFFER, fb);
        glBindTexture(GL_TEXTURE_2D, antes);
        glActiveTexture(activa);
        if (estado != GL_FRAMEBUFFER_COMPLETE || glGetError() != GL_NO_ERROR) {
            fprintf(stderr, "graficos: sin textura de profundidad (0x%x): los pases siguen sin ella\n", estado);
            fallo = true;
            return 0;
        }
        profAncho = ancho;
        profAlto = alto;
        fprintf(stderr, "graficos: profundidad %dx%d\n", ancho, alto);
    }
    *framebuffer = fbProf;
    return texProf;
}

extern "C" void resa_fx_dibujar(const ResaFxDatos *d, unsigned tex, unsigned prof)
{
    Programa *p = ElPrograma(d->pase);
    if (!p)
        return;

    // lo que el pase cambia, para dejarlo como estaba (la cola de render guarda su estado y no lo vuelve a poner)
    GLint programa, activa, tex0, buffer, vista[4];
    GLint attrActivo, attrTam, attrTipo, attrNorm, attrPaso, attrBuffer;
    GLvoid *attrPuntero;
    GLboolean mezcla, profundidad, caras, tijera, plantilla, escribeProf, mascara[4];
    glGetIntegerv(GL_CURRENT_PROGRAM, &programa);
    glGetIntegerv(GL_ACTIVE_TEXTURE, &activa);
    glActiveTexture(GL_TEXTURE0);
    glGetIntegerv(GL_TEXTURE_BINDING_2D, &tex0);
    glGetIntegerv(GL_ARRAY_BUFFER_BINDING, &buffer);
    glGetIntegerv(GL_VIEWPORT, vista);
    glGetVertexAttribiv(0, GL_VERTEX_ATTRIB_ARRAY_ENABLED, &attrActivo);
    glGetVertexAttribiv(0, GL_VERTEX_ATTRIB_ARRAY_SIZE, &attrTam);
    glGetVertexAttribiv(0, GL_VERTEX_ATTRIB_ARRAY_TYPE, &attrTipo);
    glGetVertexAttribiv(0, GL_VERTEX_ATTRIB_ARRAY_NORMALIZED, &attrNorm);
    glGetVertexAttribiv(0, GL_VERTEX_ATTRIB_ARRAY_STRIDE, &attrPaso);
    glGetVertexAttribiv(0, GL_VERTEX_ATTRIB_ARRAY_BUFFER_BINDING, &attrBuffer);
    glGetVertexAttribPointerv(0, GL_VERTEX_ATTRIB_ARRAY_POINTER, &attrPuntero);
    mezcla = glIsEnabled(GL_BLEND);
    profundidad = glIsEnabled(GL_DEPTH_TEST);
    caras = glIsEnabled(GL_CULL_FACE);
    tijera = glIsEnabled(GL_SCISSOR_TEST);
    plantilla = glIsEnabled(GL_STENCIL_TEST);
    glGetBooleanv(GL_DEPTH_WRITEMASK, &escribeProf);
    glGetBooleanv(GL_COLOR_WRITEMASK, mascara);

    if (!cuadro) {
        static const GLfloat q[] = {-1.0f, -1.0f, 1.0f, -1.0f, -1.0f, 1.0f, 1.0f, 1.0f};
        glGenBuffers(1, &cuadro);
        glBindBuffer(GL_ARRAY_BUFFER, cuadro);
        glBufferData(GL_ARRAY_BUFFER, sizeof(q), q, GL_STATIC_DRAW);
    }

    glDisable(GL_BLEND);
    glDisable(GL_DEPTH_TEST);
    glDisable(GL_CULL_FACE);
    glDisable(GL_SCISSOR_TEST);
    glDisable(GL_STENCIL_TEST);
    glDepthMask(GL_FALSE);
    glColorMask(GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE);
    glViewport(0, 0, d->ancho, d->alto);
    glUseProgram(p->id);
    glBindTexture(GL_TEXTURE_2D, tex);
    float niveles = 0.0f;
    if (d->opciones & RESA_FX_MIPMAPS) {
        glGenerateMipmap(GL_TEXTURE_2D);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR);
        // el indice del ultimo nivel (el de 1 pixel, la media de la imagen)
        for (int lado = d->ancho > d->alto ? d->ancho : d->alto; lado > 1; lado >>= 1)
            niveles += 1.0f;
    } else {
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
    }
    GLint tex1 = 0;
    glActiveTexture(GL_TEXTURE1);
    glGetIntegerv(GL_TEXTURE_BINDING_2D, &tex1);
    glBindTexture(GL_TEXTURE_2D, prof);
    glActiveTexture(GL_TEXTURE0);
    if (p->mips >= 0)
        glUniform1f(p->mips, niveles);
    if (p->hayProf >= 0)
        glUniform1f(p->hayProf, prof ? 1.0f : 0.0f);
    if (p->planos >= 0)
        glUniform2f(p->planos, d->cerca, d->lejos);
    if (p->ventana >= 0)
        glUniform2f(p->ventana, d->ventana[0], d->ventana[1]);
    if (p->texel >= 0)
        glUniform2f(p->texel, 1.0f / d->ancho, 1.0f / d->alto);
    if (p->resolucion >= 0)
        glUniform2f(p->resolucion, (float)d->ancho, (float)d->alto);
    if (p->color1 >= 0)
        glUniform4fv(p->color1, 1, d->color1);
    if (p->color2 >= 0)
        glUniform4fv(p->color2, 1, d->color2);
    if (p->clima >= 0)
        glUniform4fv(p->clima, 1, d->clima);
    if (p->aspecto >= 0 && d->alto > 0)
        glUniform1f(p->aspecto, (float)d->ancho / d->alto);
    if (p->tiempo >= 0)
        glUniform1f(p->tiempo, d->tiempo);
    if (p->param >= 0)
        glUniform4fv(p->param, 1, d->param);
    if (p->param2 >= 0)
        glUniform4fv(p->param2, 1, d->param + 4);
    glBindBuffer(GL_ARRAY_BUFFER, cuadro);
    glEnableVertexAttribArray(0);
    glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, 0, 0);
    glDrawArrays(GL_TRIANGLE_STRIP, 0, 4);

    // de vuelta
    glActiveTexture(GL_TEXTURE1);
    glBindTexture(GL_TEXTURE_2D, tex1);
    glActiveTexture(GL_TEXTURE0);
    glBindBuffer(GL_ARRAY_BUFFER, attrBuffer);
    glVertexAttribPointer(0, attrTam, attrTipo, attrNorm, attrPaso, attrPuntero);
    if (!attrActivo)
        glDisableVertexAttribArray(0);
    glBindBuffer(GL_ARRAY_BUFFER, buffer);
    glBindTexture(GL_TEXTURE_2D, tex0);
    glActiveTexture(activa);
    glUseProgram(programa);
    glViewport(vista[0], vista[1], vista[2], vista[3]);
    glColorMask(mascara[0], mascara[1], mascara[2], mascara[3]);
    glDepthMask(escribeProf);
    if (mezcla)
        glEnable(GL_BLEND);
    if (profundidad)
        glEnable(GL_DEPTH_TEST);
    if (caras)
        glEnable(GL_CULL_FACE);
    if (tijera)
        glEnable(GL_SCISSOR_TEST);
    if (plantilla)
        glEnable(GL_STENCIL_TEST);
}
