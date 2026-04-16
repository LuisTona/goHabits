import { Component } from "@angular/core";
import { HttpClient } from "@angular/common/http";
import { AuthService } from "../../services/auth.service";
import { CommonModule } from "@angular/common";
@Component({
  selector: "app-habitos",
  templateUrl: "./habitos.html",
  styleUrls: ["./habitos.css"],
  imports: [CommonModule]
})
export class Habitos {

  constructor(private http: HttpClient, private authService: AuthService){}
  private readonly apiUrl = "http://localhost:8000"
  
  private tickInterval: any;
  
  listaHabitos: any[] = [];
  // hay que mirar como se evaluara si se ha completado esa semana o no, viendo el objetivo semanal y 
  // comparandolo con en nº de veces que se ha completado esa semana veces_completado
  // Tambien se evaluara si se ha iniciado el habito o no, en caso de haberse iniciado se traera el tiempo restante
  // eso se ejecutara en el backend o en el front, en el front se puede traer la hora de inicio y restarlo a la hora actual
  // asi da el tiempo restante y no sobrecargando el backend
  // si un habito se pausa y no se completa en el dia, se reiniciara a las 00:00h
  //  
  listaHabitosEjemplo = [
    {
      id:1,
      nombre:'a',
      diasCompletado:3,
      completadoHoy:false,
      objetivoSemanal:5,
      duracionHabito:10, //Cuando introduzcan los minutos en la duracion del habito, cambiarlo a segundos
      siguienteNivel:15,
      imgNivel:'asd',
      duracionRestante:null,
      completado:false, //Completado semanalmente, no diariamente
      estado:'pendiente' //Añadir estado para saber si el habito esta en progreso, pausado, completado o pendiente en el backend
    },
    {
      id:3,
      nombre:'aasd',
      diasCompletado:4,
      completadoHoy:false,
      objetivoSemanal:7,
      duracionHabito:600,
      siguienteNivel:7,
      imgNivel:'asd',
      duracionRestante:null,
      completado:false,
      estado:'pendiente'
    }
  ]


  ngOnInit(){
    this.getHabitos()
    this.cargarHabitosLocal();
    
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
        console.error(err);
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
    }else{
      return 'pending'
    }
  }

  iniciar(habito:any){
    const token = this.authService.getToken()
    if(!token) return;

    if(habito.estado === 'completado' || habito.estado === 'enProgreso') return;
    
    habito.estado = 'enProgreso';
    
    if(!habito.duracionRestante){
      habito.duracionRestante = habito.duracionHabito;
    }
    
    if(!habito.horaInicio){
      habito.horaInicio = Date.now();
      
    }
    this.guardarHabitosLocal();
    this.iniciarHabitoBackend(habito);
  }
  
  eliminarHabito(habito:any){
    const token = this.authService.getToken()
    if(!token) return;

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
    const tiempoTranscurrido = Math.floor((Date.now() - habito.horaInicio) / 1000);
    
    habito.duracionRestante = Math.max(habito.duracionRestante - tiempoTranscurrido, 0);
    habito.horaInicio = null;
    
    if(habito.duracionRestante <= 0){
      habito.estado = 'completado';
    }else{
      habito.estado = 'pausado';
    }

    this.pausarHabitoBackend(habito);
    this.getEstado(habito);
    this.guardarHabitosLocal();
  }

  getTiempoActual(habito:any){
    if(habito.estado !== 'enProgreso' && !habito.horaInicio){
      return habito.duracionRestante;
    }
    const tiempoTranscurrido = Math.floor((Date.now() - habito.horaInicio) / 1000);
    const actual = habito.duracionRestante - tiempoTranscurrido;
    
    if(actual <= 0){
      habito.estado = 'completado';
      habito.horaInicio = null;
      this.guardarHabitosLocal();
      return 0;
    }
    
    return actual;
  }

  guardarHabitosLocal(){
    localStorage.setItem('habitos', JSON.stringify(this.listaHabitos));
  }
  
  cargarHabitosLocal(){
    const habitosGuardados = localStorage.getItem('habitos');
    if(habitosGuardados){
      this.listaHabitos = JSON.parse(habitosGuardados);
    }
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
        habito.duracionRestante = res.duracionRestante;
        habito.estado = res.estado;
        this.guardarHabitosLocal();
      },
      error: (err) =>{
        console.error(err);
      }
    })
  }

  pausarHabitoBackend(habito:any){
    // aqui se haria la llamada al backend para pausar el habito, enviando el id del habito y el tiempo transcurrido
    // el backend responderia con el tiempo restante y el estado del habito, que se actualizarian en la interfaz
    const token = this.authService.getToken()
    if(!token) return;

    this.http.post<any>(`${this.apiUrl}/usuarios/pausarHabito`, habito, {headers: { Authorization: `Bearer ${token}` }}).subscribe({
      next: (res) =>{
        habito.duracionRestante = res.duracionRestante;
        habito.estado = res.estado;
        this.guardarHabitosLocal();
      },
      error: (err) =>{
        console.error(err);
      }
    })
  }
}