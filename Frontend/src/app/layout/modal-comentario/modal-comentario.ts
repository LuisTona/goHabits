import { Component, Input, Output, EventEmitter } from "@angular/core";
import { HttpClient } from "@angular/common/http";
import { AuthService } from "../../services/auth.service";
@Component({
    selector: 'app-modal-comentarios',
    imports:[],
    templateUrl: './modal-comentario.html',
    styleUrls:['./modal-comentario.css'],
})
export class ModalComentarios{
    constructor(private http:HttpClient, private auth: AuthService){}
    private readonly apiUrl = 'http://localhost:8000';
    @Output() cerrar = new EventEmitter<void>();
    @Output() comentarioPublicado = new EventEmitter<void>();

    @Input() idPublicacion?: number;
    limit = 10;
    offset = 0;
    cargando = false;
    hayMas = true;
    comentarios: any[] = [];
    
    ngOnInit(){
        this.getComentarios(this.idPublicacion);
    }

    getComentarios(idPublicacion?: number){
        if(!idPublicacion) return;
        const token = this.auth.getToken()
        if(!token) return;

        this.http.get<any>(`${this.apiUrl}/usuarios/getComentarios?limit=${this.limit}&offset=${this.offset}&idPublicacion=${idPublicacion}`, { headers: { Authorization: `Bearer ${token}` } }).subscribe({
            next: (res)=>{
                const nuevos = res.comentarios ??[];

                this.comentarios = [...this.comentarios, ...nuevos]
                this.offset += nuevos.length

                if(nuevos.length < this.limit){
                    this.hayMas = false;
                }

                this.cargando= false
            },
            error: (err)=>{
                console.error(err)
                this.cargando = false;
            }
        })
    }
    
    cerrarModal(){
        this.cerrar.emit()
    }

  onScroll(event: Event){
    const element = event.target as HTMLElement;
    if(this.cargando || !this.hayMas) return;


    const cercaDelFinal = element.scrollTop + element.clientHeight >= element.scrollHeight - 150;

    if(cercaDelFinal){
      this.getComentarios(this.idPublicacion)
    }
  }

    publicarComentario(){
        const input = document.getElementById('comentarioPublicacion') as HTMLInputElement
        const comentario = input.value.trim()
        if(!comentario) return;

        const token = this.auth.getToken()
        if(!token) return;

        this.http.post<any>(`${this.apiUrl}/usuarios/publicarComentario/${this.idPublicacion}`, {comentario},{ headers: { Authorization: `Bearer ${token}` } }).subscribe({
            next: (res)=>{
                input.value = '';
                this.recargarComentarios()
                this.comentarioPublicado.emit()
            },
            error: (err) =>{
                console.error(err)
            }
        })
    }

    recargarComentarios(){
        this.comentarios = []
        this.offset = 0;
        this.hayMas = true;
        this.cargando = false;
        this.getComentarios(this.idPublicacion);
    }

    autoResize(textarea: HTMLTextAreaElement) {
        textarea.style.height = 'auto';

        const maxHeight = 130;

        textarea.style.height =
            Math.min(textarea.scrollHeight, maxHeight) + 'px';

        textarea.style.overflowY =
            textarea.scrollHeight > maxHeight ? 'auto' : 'hidden';
    }
    getImagenUsuario(comentario:any){
        return comentario.imagenUsuario
        ? `${this.apiUrl}${comentario.imagenUsuario}`
        : './defaultImage.jpg';
    }
    formatearFecha(fecha: string): string {
        const date = new Date(fecha);

        const dia = String(date.getDate()).padStart(2, '0');
        const mes = String(date.getMonth() + 1).padStart(2, '0');
        const año = date.getFullYear();

        return `${dia}/${mes}/${año}`;
    }
}