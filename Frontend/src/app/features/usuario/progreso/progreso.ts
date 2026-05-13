import { Component } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { AuthService } from '../../../services/auth.service';
import { CommonModule } from '@angular/common';
import { ModalEditarHabito } from '../../../layout/modal-editar-habito/modal-editar-habito';
import { ModalMensaje } from '../../../layout/modal-mensaje/modal-mensaje';
@Component({
  selector: 'app-progreso',
  standalone:true,
  imports: [CommonModule, ModalEditarHabito, ModalMensaje],
  templateUrl: './progreso.html',
  styleUrls: ['./progreso.css', '../../../styles/userStyles.css'],
})
export class Progreso {
  constructor(private http:HttpClient, private auth:AuthService){}
  private readonly apiUrl = 'http://localhost:8000';
  listaHabitos: any[] = [];
  mostrarModalEditar: boolean = false;
  habitoEditando: any = null;
  eliminarHabitoId: number | null = null;
  mostrarModalMensaje: boolean = false;
  mensajeModal: string = '';
  accionModalMensaje: string = '';

  ngOnInit(){
    this.getHabitos()
  }
  
  getHabitos(){
    const token = this.auth.getToken()
    if(!token) return;
    
    this.http.get<any>(`${this.apiUrl}/usuarios/getHabitosUsuario`, { headers: { Authorization: `Bearer ${token}` } }).subscribe({
      next: (res)=>{
        this.listaHabitos = res.habitos_usuario
      }
    })
  }
  
  getProgreso(habito:any){
    return Math.min((habito.diasCompletados / habito.siguienteNivel) * 100, 100)
  }
  
  getProgresoSemana(habito:any){
    return Math.min((habito.vecesCompletado / (habito.frecuencia ==='diario' ? 7 : habito.objetivo)) * 100, 100)
  }
  
  
  eliminarHabito(habito:any){
    const token = this.auth.getToken()
    if(!token) return;
    this.eliminarHabitoId = habito;
    this.mostrarModalMensaje = true;
    this.mensajeModal = '¿Estás seguro de que quieres eliminar este hábito?';
    this.accionModalMensaje = 'eliminar';
  }
  
  getImagenInsignia(img:string){
    return this.apiUrl + img
  }
  
  getNivelInsignia(url: string): string {
    const match = url.match(/lvl(\d+)/);
    
    return match ? match[1] : '0';
  }
  getEstadoTexto(estado: string): string {
    const estados: any = {
      pendiente: 'Pendiente',
      enProgreso: 'En curso',
      completado: 'Completado',
      pausado: 'Pausado'
    };
    
    return estados[estado] ?? estado;
  }
  getClaseSemana(habito:any){
    const progreso =
    habito.vecesCompletadoSemana / habito.objetivo;
    
    if(progreso >= 1) return 'completado';
    if(progreso >= .5) return 'medio';
    
    return 'bajo';
  }
  editarHabito(habito:any){
    this.habitoEditando = structuredClone(habito)
    this.mostrarModalEditar = true
  }
  cerrarModal(){
    this.mostrarModalEditar = false;
    this.mostrarModalMensaje = false
  }
  actualizarHabito(habito:any){
    this.listaHabitos = this.listaHabitos.map(h=>{
      if(h.id !== habito.id) return h
      return h = {
        ...h,
        frecuencia: habito.frecuencia,
        objetivo: habito.objetivo,
        tiempo: habito.tiempo,
        notificaciones: habito.notificaciones
      }
    })
  }
  accionModal(event: any, id: number | null){
    if(event.target.innerText === 'Confirmar'){
      this.borrarHabito(id)
    }else{
      this.cerrarModal()
    }
  }
  borrarHabito(id:number | null){
    const token = this.auth.getToken()
    if(!token) return;
    
    console.log(id)
    this.http.delete<any>(`${this.apiUrl}/usuarios/eliminarHabito?id=${id}`, {headers: { Authorization: `Bearer ${token}` }}).subscribe({
      next: (res) =>{
        this.getHabitos();
        this.mostrarModalMensaje = true;
        this.mensajeModal = 'Hábito eliminado correctamente';
        this.accionModalMensaje = 'realizado';
      },
      error: (err) =>{
        console.error(err);
        this.mostrarModalMensaje = true;
        this.mensajeModal = 'Error al eliminar el hábito por favor inténtalo de nuevo';
        this.accionModalMensaje = 'error';
      }
    })
  }
}