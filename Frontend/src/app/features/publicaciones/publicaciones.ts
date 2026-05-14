import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ModalMensaje } from '../../layout/modal-mensaje/modal-mensaje';
import { HttpClient } from '@angular/common/http';
import { AuthService } from '../../services/auth.service';
import { ModalComentarios } from '../../layout/modal-comentario/modal-comentario';
@Component({
  selector: 'app-publicaciones',
  imports: [ModalComentarios],
  templateUrl: './publicaciones.html',
  styleUrls: ['./publicaciones.css'],
})
export class Publicaciones {
  constructor(private http: HttpClient, private authService: AuthService) {}
  private readonly apiUrl = 'http://localhost:8000';
  @Input() modo: 'feed' | 'perfil' = 'feed'
  @Input() idUsuario?:number;
  limit = 10;
  offset = 0;
  cargando = false;
  hayMas=true;
  publicaciones: any[] = [];
  abrirModalComentarios:boolean = false;
  publicacionComentar?:number;
  ngOnInit(){
    this.getPublicaciones()
  }
  getPublicaciones() {
    const token = this.authService.getToken();
    
    if(!token || this.cargando || !this.hayMas) return;

    this.cargando = true;
    let url = `${this.apiUrl}/usuarios/getPublicaciones?limit=${this.limit}&offset=${this.offset}&modo=${this.modo}`

    if(this.idUsuario){
      url += `&idUsuario=${this.idUsuario}`
    }

    if(this.hayMas){
      this.http.get<any>(url, { headers: { Authorization: `Bearer ${token}` } }).subscribe({
        next: (res) => {
          const nuevas = res.publicaciones ?? [];
          nuevas.forEach((publicacion:any) =>{
            this.cargarImagenPublicacion(publicacion)  
          })
          
          this.publicaciones = [...this.publicaciones, ...nuevas];
          this.offset += nuevas.length
          if(nuevas.length < this.limit){
            this.hayMas = false;
          }
          this.cargando = false;
        },
        error: (err) => {
          console.error(err);
          this.cargando = false;
        }
      });
    }
  }
  
  onScroll(event:any){
    const element = event.target as HTMLElement;
    if(this.cargando || !this.hayMas) return;


    const cercaDelFinal = element.scrollTop + element.clientHeight >= element.scrollHeight - 40;

    if(cercaDelFinal){
      this.getPublicaciones()
    }
  }

  meGusta(idPublicacion:number){
    const token = this.authService.getToken()
    if(!token) return
    
    this.http.post<any>(`${this.apiUrl}/usuarios/toggleLike/${idPublicacion}`,{},{ headers: { Authorization: `Bearer ${token}` }}).subscribe({
      next: (res)=>{
        this.publicaciones = this.publicaciones.map((e)=>{
          if(e.id !== idPublicacion) return e
          return{
            ...e,
            likedByMe: res.liked,
            meGusta: res.liked ? e.meGusta + 1 : Math.max(e.meGusta -1, 0)
          }
        })
      },
      error: (err)=>{
        console.error(err)
      }
    })
  }

  getImagen(imgUrl?: string): string{
    if(imgUrl){
      return this.apiUrl + imgUrl
    }else{
      return './defaultImage.jpg'
    }
  }
  getImagenNivel(imgUrl?:string):string{
    
    return imgUrl? this.apiUrl + imgUrl : this.apiUrl + '/uploads/insignias/lvl6.png';
  }
  getTipoPublicacion(tipo:string): string{
    if(tipo === 'habito_creado'){
      return 'Ha creado un nuevo habito: '
    }else if( tipo === 'habito_completado'){
      return 'Ha completado el habito: '
    }else if(tipo === 'subida_nivel'){
      return 'Ha subido de nivel el habito: '
    }
    return ''
  }
  cargarImagenPublicacion(publicacion:any){
    const token = this.authService.getToken()
    if(!token || !publicacion.imagenPublicacion) return
    this.http.get(`${this.apiUrl}/usuarios/getPublicaciones/imagen/${publicacion.imagenPublicacion}`, {
      headers: { Authorization: `Bearer ${token}` },
      responseType: 'blob'
    }).subscribe({
      next: (blob) => {
        publicacion.imagenBlobUrl = URL.createObjectURL(blob);
      },
      error: (err) => console.error(err)
    });
  }
  formatearFecha(fecha: string): string {
    const date = new Date(fecha);

    const dia = String(date.getDate()).padStart(2, '0');
    const mes = String(date.getMonth() + 1).padStart(2, '0');
    const año = date.getFullYear();

    return `${dia}/${mes}/${año}`;
  }
  comentar(idPublicacion:number){
    this.abrirModalComentarios = true;
    this.publicacionComentar = idPublicacion;
  }
  cerrarModal(){
    this.abrirModalComentarios = false;
  }

  incrementarComentario(idPublicacion?:number){
    this.publicaciones = this.publicaciones.map(p =>{
      if(p.id !== idPublicacion) return p;
      return{
        ...p,
        comentarios: p.comentarios + 1
      };
    });
  }
}
