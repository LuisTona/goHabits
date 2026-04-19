import { Component } from "@angular/core";
import { HttpClient } from "@angular/common/http";
import { AuthService } from "../../services/auth.service";
import { CommonModule } from "@angular/common";
import { ModalMensaje } from "../../layout/modal-mensaje/modal-mensaje";
@Component({
  selector: "app-habitos",
  templateUrl: "./habitos.html",
  styleUrls: ["./habitos.css"],
  imports: [CommonModule, ModalMensaje]
})
export class Habitos {

  constructor(private http: HttpClient, private authService: AuthService){}
  private readonly apiUrl = "http://localhost:8000"
  
  private tickInterval: any;
  
  eliminarHabitoId: number | null = null;
  mostrarModalMensaje: boolean = false;
  mensajeModal: string = '';
  mostrarModalMensajeError: boolean = false;
  mensajeModalError: string = '';
  accionModalMensaje: string = '';
  listaHabitos: any[] = [];
  // hay que mirar como se evaluara si se ha completado esa semana o no, viendo el objetivo semanal y 
  // comparandolo con en nº de veces que se ha completado esa semana veces_completado
  // Tambien se evaluara si se ha iniciado el habito o no, en caso de haberse iniciado se traera el tiempo restante
  // eso se ejecutara en el backend o en el front, en el front se puede traer la hora de inicio y restarlo a la hora actual
  // asi da el tiempo restante y no sobrecargando el backend
  // si un habito se pausa y no se completa en el dia, se reiniciara a las 00:00h

  ngOnInit(){
    this.getHabitos()
    
    this.tickInterval = setInterval(() => {
      this.listaHabitos = [...this.listaHabitos]
    }
    , 1000);
  }

  ngOnDestroy(){
    clearInterval(this.tickInterval);
  }

  getHabitos(){
    const token = this.authService.getToken()
    this.http.get<any>(`${this.apiUrl}/usuarios/getHabitosUsuario`, {headers: { Authorization: `Bearer ${token}` }}).subscribe({
      next: (res) =>{
        this.listaHabitos = res.habitos_usuario;
        return this.listaHabitos;
      },
      error: (err) =>{
        this.mensajeModalError = 'Error al cargar los hábitos por favor inténtalo de nuevo';
        this.accionModalMensaje = 'error';
      }
    })
  }

  // obtener el estado del habito para mostrarlo en la interfaz, se puede usar para cambiar el color o el icono segun el estado
  getEstado(habito:any){
    if(habito.estado === 'completado'){
      return 'completed'
    }else if (habito.estado === 'enProgreso') {
      return 'inProgress'
    }else if(habito.estado === 'pausado'){
      return 'paused'
    }
    return 'pending'
  }

  iniciar(habito:any){
    const token = this.authService.getToken()
    if(!token) return;

    if(habito.estado === 'completado' || habito.estado === 'enProgreso') return;

    this.iniciarHabitoBackend(habito);
    
  }
  
  eliminarHabitoButton(habito:any){
    const token = this.authService.getToken()
    if(!token) return;
    this.eliminarHabitoId = habito.id;
    this.mostrarModalMensaje = true;
    this.mensajeModal = '¿Estás seguro de que quieres eliminar este hábito?';
    this.accionModalMensaje = 'eliminar';
  }
  
  changeState(habito:any){
    
    if(habito.estado === 'pausado'){
      this.iniciar(habito);
    }else if(habito.estado === 'enProgreso'){
      this.pausar(habito);
    }
  }
  
  pausar(habito:any){

    if(habito.estado === 'completado' || !habito.horaInicio) return;
    const inicio = new Date(habito.horaInicio).getTime();
    const tiempoTranscurrido = Math.floor((Date.now() - inicio) / 1000);

    habito.duracionRestante = Math.max(habito.duracionRestante - tiempoTranscurrido, 0);
    habito.horaInicio = null;
    this.pausarHabitoBackend(habito);
  }

  getTiempoActual(habito:any){
    if(habito.estado !== 'enProgreso' || !habito.horaInicio) return habito.duracionRestante;
    
    if(!habito.duracionRestante){
      habito.duracionRestante = habito.duracionHabito;
    }
    const inicio = new Date(habito.horaInicio).getTime();
    const tiempoTranscurrido = Math.floor((Date.now() - inicio) / 1000);
    const actual = habito.duracionRestante - tiempoTranscurrido;

    if(actual <= 0 && habito.horaInicio){
      habito.estado = 'completado';
      habito.horaInicio = null;
      this.habitoCompletado(habito);
      return 0;
    }

    return actual;
  }

  formatearTiempo(segundos:number){
    const minutos = Math.floor(segundos / 60);
    const segundosRestantes = segundos % 60;
    return `${minutos}m ${segundosRestantes}s`;
  }

  getProgreso(habito:any){
    return Math.min((habito.diasCompletados / habito.siguienteNivel) * 100, 100)
  }

  // dependiendo del estado del habito, el boton de iniciar cambiara a pausar o continuar,
  // si el habito esta en progreso se mostrara el boton de pausar,
  // si esta pausado se mostrara el boton de continuar, si esta completado no se mostrara ningun boton
  getName(habito:any){
    if(habito.estado === 'enProgreso'){
      return 'Pausar';
    }else if(habito.estado === 'pausado'){
      return 'Continuar';
    }else{
      return 'Iniciar';
    }
  }
  getImagenUrl(path:string) : string{
    return `${this.apiUrl}${path}`;
  }
  iniciarHabitoBackend(habito:any){
    // aqui se haria la llamada al backend para iniciar el habito, enviando el id del habito y la hora de inicio
    // el backend responderia con el tiempo restante y el estado del habito, que se actualizarian en la interfaz
    const token = this.authService.getToken()
    if(!token) return;

    this.http.post<any>(`${this.apiUrl}/usuarios/iniciarHabito`, habito, {headers: { Authorization: `Bearer ${token}` }}).subscribe({
      next: (res) =>{
        this.getHabitos();
      },
      error: (err) =>{
        this.mensajeModalError = 'Error al iniciar el hábito por favor inténtalo de nuevo';
        this.accionModalMensaje = 'error';
      }
    })
  }

  pausarHabitoBackend(habito:any){
    // aqui se haria la llamada al backend para pausar el habito, enviando el id del habito y el tiempo transcurrido
    // el backend responderia con el tiempo restante y el estado del habito, que se actualizarian en la interfaz
    const token = this.authService.getToken()
    if(!token) return;

    this.http.patch<any>(`${this.apiUrl}/usuarios/pausarHabito`, habito, {headers: { Authorization: `Bearer ${token}` }}).subscribe({
      next: (res) =>{
        this.getHabitos();
      },
      error: (err) =>{
        this.mensajeModalError = 'Error al pausar el hábito por favor inténtalo de nuevo';
        this.accionModalMensaje = 'error';
      }
    })
  }
  eliminarHabito(id:number | null){
    const token = this.authService.getToken()
    if(!token) return;

    this.http.delete<any>(`${this.apiUrl}/usuarios/eliminarHabito?id=${id}`, {headers: { Authorization: `Bearer ${token}` }}).subscribe({
      next: (res) =>{
        this.getHabitos();
        this.mensajeModal = 'Hábito eliminado correctamente';
        this.accionModalMensaje = 'realizado';
      },
      error: (err) =>{
        this.mensajeModalError = 'Error al eliminar el hábito por favor inténtalo de nuevo';
        this.accionModalMensaje = 'error';
      }
    })
  }

  habitoCompletado(habito:any){
    // aqui se haria la llamada al backend para marcar el habito como completado, enviando el id del habito
    // el backend responderia con el nuevo estado del habito y los dias completados, que se actualizarian en la interfaz
    const token = this.authService.getToken()
    if(!token) return;
  }

  accionModal(event: any, id: number | null){
    if(event.target.innerText === 'Confirmar'){
      this.eliminarHabito( id );
    }else{
      this.cerrarModal()
    }
  }
  cerrarModal(){
    this.mostrarModalMensaje = false;
  }
}