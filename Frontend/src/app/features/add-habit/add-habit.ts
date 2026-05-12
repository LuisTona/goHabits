import { Component, HostListener, EventEmitter, Output } from '@angular/core';
import { FormsModule } from '@angular/forms';
import {CanDeactivateFn} from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { Router } from '@angular/router';
import { AuthService } from '../../services/auth.service';
import { CrearPublicacion } from "../crear-publicacion/crear-publicacion";
import { ModalMensaje } from '../../layout/modal-mensaje/modal-mensaje';
// Confirmar si el usuario quiere crear una publicacion despues de crear el habito o no,
// si no quiere crear la publicacion se le redirigira a la pagina de habitos,
// si quiere crear la publicacion se le abrira el modal de crear publicacion y 
// al cerrar ese modal se le redirigira a la pagina de habitos
export interface CanLeave{
  cambiosGuardados: boolean;
}

export const cambioNoGuardado: CanDeactivateFn<CanLeave> = (component: CanLeave) => {
  if(component?.cambiosGuardados){
    return confirm("Tienes cambios sin guardar. ¿Estás seguro de que quieres salir?");
  }
  return true;
}; 

@Component({
  selector: 'app-add-habit',
  imports: [FormsModule, CrearPublicacion, ModalMensaje],
  templateUrl: './add-habit.html',
  styleUrls: ['./add-habit.css'],
})


export class AddHabit {

  constructor(private http: HttpClient, private router: Router, private authService: AuthService) {}
  private readonly apiUrl = "http://localhost:8000/usuarios";
  @HostListener('window:beforeunload', ['$event'])
  unloadNotification($event: any) {
    if (this.cambiosGuardados) {
      $event.returnValue = true;
    }
  }
  
  @Output() cerrar = new EventEmitter<void>();
  
  // Funcion para cerrar la ventana modal del habito que estamos creando
  cerrarModal() {
    if (this.cambiosGuardados && !this.crearHabito) {
      const confirmacion = confirm("Tienes cambios sin guardar. ¿Estás seguro de que quieres cerrar?");
      if (confirmacion) {
        this.resetData();
        this.cerrar.emit();
      }
    }else if(!this.cambiosGuardados && !this.crearHabito || this.crearHabito) {
      this.resetData();
      this.cerrar.emit();
    }
  }

  selectedOption: string = '';
  cambiosGuardados: boolean = false;
  habitosPredefinidos: any[] = [];
  crearHabito: boolean = true;
  habito = {
    nombre: '',
    frecuencia: '',
    goal: '',
    tiempo:'',
    notificaciones: false,
    personalizado: false
  };
  // Variables para el mensaje de error
  errorGoalLetras: boolean = false;
  errorGoal: boolean = false;
  errorTiempo: boolean = false;
  errorTiempoLetras: boolean = false;
  mensajeModal: string = '';
  accionModalMensaje: string = '';
  mostrarModalMensaje: boolean = false;
  idHabitoCreado:number | null = null;

  onChange() {
    this.cambiosGuardados = true;
  }

  // Funcion que carga la lista de habitos predefinidos
  ngOnInit() {
    this.getHabitosPredefinidos();
  }
  
  getHabitosPredefinidos() {
    this.http.get<any>(`${this.apiUrl}/habitosPredefinidos`).subscribe({
      next: (res) => {
        this.habitosPredefinidos = res.habitos_predefinidos;
        return this.habitosPredefinidos;
      },
      error: (err) => {
        this.mostrarModalMensaje = true;
        this.mensajeModal = 'Error al cargar los hábitos predefinidos por favor inténtalo de nuevo';
        this.accionModalMensaje = 'error';
      }
    });
  }

  // Lógica para guardar los cambios del hábito
  guardarCambios() {
    this.comprobacion();
    if(!this.errorGoal && !this.errorTiempo && !this.errorGoalLetras && !this.errorTiempoLetras) {
      
      const token = this.authService.getToken();
      
      this.habito.tiempo = (parseInt(this.habito.tiempo) * 60).toString();

      this.http.post<any>(`${this.apiUrl}/crearHabito`, this.habito, { headers: { Authorization: `Bearer ${token}` } }).subscribe({
        next: (res) => {
          this.idHabitoCreado = res.idHabito;
          this.resetData();
          this.cambiosGuardados = false;
          this.mostrarModalMensaje = true;
          this.mensajeModal = 'Hábito creado correctamente, ¿quieres crear una publicación sobre tu nuevo hábito?';
          this.accionModalMensaje = 'confirmacion';
        },
        error: (err) => {
          this.mostrarModalMensaje = true;
          this.mensajeModal = 'Error al crear el hábito por favor inténtalo de nuevo';
          this.accionModalMensaje = 'error';
        }
      });
    }
  }
  
  // Resetea los datos del hábito al cambiar de opción
  resetData() {
    
    this.habito = {
      nombre: '',
      frecuencia: '',
      goal: '',
      tiempo:'',
      notificaciones: false,
      personalizado: this.habito.personalizado
    };

    this.errorGoalLetras = false;
    this.errorGoal = false;
    this.errorTiempo = false;
    this.errorTiempoLetras = false;
    this.cambiosGuardados = false;
    this.crearHabito = true;
  }

  // Funcion que selecciona la opcion del usuario de crear un habito personalizado o un habito de la lista
  opcion(event: Event) {
    event.preventDefault();
    const target = event.target as HTMLElement;
    this.selectedOption = target.getAttribute('data-opcion') || '';
    
    if(this.selectedOption === 'crearHabitoPropio') {
      this.habito.personalizado = true;
    } else {
      this.habito.personalizado = false;
    }
    
    this.resetData();
  }

  // Funcion que comprueba y valida errores de los datos introducidos por el usuario
  comprobacion() {
    if(this.habito.frecuencia === 'diario'){
      this.habito.goal = '1';
    }
    if(isNaN(Number(this.habito.goal)) || this.habito.goal.trim() === '') {
      this.errorGoalLetras = true;
      this.errorGoal = false;
    } else if(parseInt(this.habito.goal) > 7 && this.habito.frecuencia === 'semanal') {
      this.errorGoal = true;
      this.errorGoalLetras = false;
    } else if(parseInt(this.habito.goal) > 30 && this.habito.frecuencia === 'mensual') {
      this.errorGoal = true;
      this.errorGoalLetras = false;
    } else {
      this.errorGoal = false;
      this.errorGoalLetras = false;
    }
    
    if(isNaN(Number(this.habito.tiempo)) || this.habito.tiempo.trim() === '') {
      this.errorTiempoLetras = true;
      this.errorTiempo = false;
    } else if(parseInt(this.habito.tiempo) < 10) {
      this.errorTiempo = true;
      this.errorTiempoLetras = false;
    } else {
      this.errorTiempo = false;
      this.errorTiempoLetras = false;
    }
  }

  habitoSeleccionado(event: Event) {
    const target = event.target as HTMLElement;
    const nombreHabito = target.innerText;
    this.habito.nombre = this.habitosPredefinidos.find(h => h.nombre === nombreHabito).nombre;
    this.onChange();
  }

  volverASeleccionar() {
    this.resetData();
    this.selectedOption = '';
  }
  
  accionModal(event: any) {
    if(event.target.innerText === 'Confirmar'){

      this.mostrarModalMensaje = false;
      this.crearHabito = false;
    }else{
      this.cerrarModal();
      this.router.navigate(['/habitos']);
    }
  }
}
