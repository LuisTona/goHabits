import { Component, Output, EventEmitter } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { AuthService } from '../../services/auth.service';
@Component({
  selector: 'app-notificaciones',
  imports: [],
  templateUrl: './notificaciones.html',
  styleUrl: './notificaciones.css',
})
export class Notificaciones {
  
  constructor(private http:HttpClient, private auth:AuthService){}
  private readonly apiUrl="http://localhost:8000"
  @Output() cerrar = new EventEmitter<void>();
  
  notificaciones: any[] = [];
  limit = 10;
  offset = 0;
  cargando = false;
  hayMas=true;

  cerrarModal() {
    this.cerrar.emit()
  }
  ngOnInit(){
    this.getNotificaciones()
  }

  getNotificaciones(){
    const token = this.auth.getToken()

    if(!token || this.cargando || !this.hayMas) return;
    
    this.cargando = true;
    
    if(this.hayMas){
      this.http.get<any>(`${this.apiUrl}/usuarios/getNotificaciones?limit=${this.limit}&offset=${this.offset}`, {headers:{Authorization: `Bearer ${token}` }}).subscribe({
        next: (res)=>{
          const nuevas = res.notificaciones ?? [];
          
          this.notificaciones = [...this.notificaciones, ...nuevas]
          this.offset += nuevas.length
  
          if(nuevas.length < this.limit){
            this.hayMas = false;
          }
  
          this.cargando = false;
        },
        error: (err) =>{
          console.error(err);
          this.cargando = false;
        }
      })
    }
  }

  onScroll(event: Event){
    const element = event.target as HTMLElement;
    if(this.cargando || !this.hayMas) return;


    const cercaDelFinal = element.scrollTop + element.clientHeight >= element.scrollHeight - 40;

    if(cercaDelFinal){
      this.getNotificaciones()
    }
  }

mensajeNotificacion(notificacion: any): string {

  if(notificacion.tipo === 'solicitud-seguimiento'){
    return `${notificacion.usuarioOrigen} ha solicitado seguirte`;
  }

  if(notificacion.tipo === 'follow'){
    return `${notificacion.usuarioOrigen} ha empezado a seguirte`;
  }

  if(notificacion.tipo === 'like'){
    return `${notificacion.usuarioOrigen} le ha dado me gusta a tu publicación`;
  }

  if(notificacion.tipo === 'comment'){
    return `${notificacion.usuarioOrigen} ha comentado tu publicación`;
  }

  return '';
}

  iconoNotificacion(tipo: string): string {

    if(tipo === 'solicitud-seguimiento'){
      return './person_add.svg';
    }

    if(tipo === 'follow'){
      return './person_add.svg';
    }

    if(tipo === 'like'){
      return './likeFill.svg';
    }

    if(tipo === 'comment'){
      return './comments.svg';
    }

    return './notification.svg';
  }

  accionSolicitud(event:any){
    const accion = event.target.textContent
    const idNotificacion = Number(event.target.id)
    
    const token = this.auth.getToken()
    if(!token) return

    if(accion === 'Aceptar'){
      this.http.post(`${this.apiUrl}/usuarios/aceptarSolicitud`, {idNotificacion} ,{headers:{Authorization: `Bearer ${token}` }}).subscribe({
        next:()=>{
          this.notificaciones = this.notificaciones.filter(
            n => n.is !== idNotificacion
          )
          this.recargarNotificaciones()
        },
        error:(e)=>{
          console.error(e);
        }
      })
    }else if(accion === 'Eliminar'){
      this.http.delete<any>(`${this.apiUrl}/usuarios/rechazarSolicitud?id=${idNotificacion}`, {headers:{Authorization: `Bearer ${token}` }}).subscribe({
        next:()=>{
          this.notificaciones = this.notificaciones.filter(
            n => n.id !== idNotificacion
          )
        },
        error:(e)=>{
          console.error(e);
        }
      })
    }
  }
  recargarNotificaciones(){
    this.notificaciones = [];
    this.offset = 0;
    this.hayMas = true;
    this.cargando = false;
    this.getNotificaciones();
  }
}
