import { Component } from "@angular/core";
import { HttpClient } from "@angular/common/http";
import { AuthService } from "../../services/auth.service";
import { CommonModule } from "@angular/common";
import { ModalMensaje } from "../../layout/modal-mensaje/modal-mensaje";
import { CrearPublicacion } from "../crear-publicacion/crear-publicacion";
@Component({
  selector: "app-habitos",
  templateUrl: "./habitos.html",
  styleUrls: ["./habitos.css"],
  imports: [CommonModule, ModalMensaje, CrearPublicacion]
})
export class Habitos {

  constructor(private http: HttpClient, private authService: AuthService){}
  private readonly apiUrl = "http://localhost:8000"
  
  private tickInterval: any;
  
  eliminarHabitoId: number | null = null;
  mostrarModalMensaje: boolean = false;
  mensajeModal: string = '';
  accionModalMensaje: string = '';
  listaHabitos: any[] = [];
  listaHabitosOriginal: any[] = [];
  filtroFrecuenciaValor = 'todos';
  filtroEstadoValor = 'todos';
  crearPublicacion:boolean = false;
  idHabito:number | null = null
  accion:string = '';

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
        this.listaHabitosOriginal = res.habitos_usuario;
        this.aplicarFiltros();
      },
      error: (err) =>{
        this.mostrarModalMensaje = true;
        this.mensajeModal = 'Error al cargar los hábitos por favor inténtalo de nuevo';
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
    this.accion='eliminar';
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
    const tiempoTranscurrido = Math.max(Math.floor((Date.now() - inicio) / 1000), 0);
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
    const tiempoTranscurrido = Math.max(Math.floor((Date.now() - inicio) / 1000), 0);
    const actual = habito.duracionRestante - tiempoTranscurrido;

    if(actual <= 0 && habito.horaInicio){
      habito.estado = 'completado';
      habito.horaInicio = null;
      this.idHabito = habito.id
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
        this.mostrarModalMensaje = true;
        this.mensajeModal = 'Error al iniciar el hábito por favor inténtalo de nuevo';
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
        this.mostrarModalMensaje = true;
        this.mensajeModal = 'Error al pausar el hábito por favor inténtalo de nuevo';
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
        this.mostrarModalMensaje = true;
        this.mensajeModal = 'Hábito eliminado correctamente';
        this.accionModalMensaje = 'realizado';
      },
      error: (err) =>{
        this.mostrarModalMensaje = true;
        this.mensajeModal = 'Error al eliminar el hábito por favor inténtalo de nuevo';
        this.accionModalMensaje = 'error';
      }
    })
  }

  habitoCompletado(habito:any){
    // aqui se haria la llamada al backend para marcar el habito como completado, enviando el id del habito
    // el backend responderia con el nuevo estado del habito y los dias completados, que se actualizarian en la interfaz
    const token = this.authService.getToken()
    if(!token) return;

    this.http.post<any>(`${this.apiUrl}/usuarios/habitoCompletado`, habito, {headers: { Authorization: `Bearer ${token}` }}).subscribe({
      next: (res) =>{
        this.accion = 'completado';
        this.mostrarModalMensaje = true;
        this.mensajeModal = 'Enhorabuena has completado un habito, ¿quieres crear una publicacion?';
        this.accionModalMensaje = 'confirmacion';
        this.getHabitos();
      },
      error: (err) =>{
        this.mostrarModalMensaje = true;
        this.mensajeModal = 'Error al completar el hábito por favor inténtalo de nuevo';
        this.accionModalMensaje = 'error';
      }
    })
  }

  accionModal(event: any, id: number | null, accion:string){
    if(event.target.innerText === 'Confirmar' && accion ==='eliminar'){
      this.eliminarHabito( id );
    }else if(event.target.innerText === 'Confirmar' && accion==='completado'){
        this.crearPublicacion = true;
    }else{
      console.log('aaaa');
      this.cerrarModal()
    }
    console.log('aaaa');
  }
  cerrarModal(){
    console.log('aaaa');
    this.mostrarModalMensaje = false;
  }

  filtroFrecuencia(event: Event){
    const target = event.target as HTMLSelectElement;
    this.filtroFrecuenciaValor = target.value;
    this.aplicarFiltros();
  }
  
  filtroEstado(event: Event){
    const target = event.target as HTMLSelectElement;
    this.filtroEstadoValor = target.value;
    this.aplicarFiltros();
  }

  aplicarFiltros(){
    this.listaHabitos = this.listaHabitosOriginal.filter(habito => {
    const cumpleFrecuencia =
      this.filtroFrecuenciaValor === 'todos' ||
      habito.frecuencia === this.filtroFrecuenciaValor;

    const cumpleEstado =
      this.filtroEstadoValor === 'todos' ||
      habito.estado === this.filtroEstadoValor;
    return cumpleFrecuencia && cumpleEstado;
  });
  }
}