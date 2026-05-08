import { Component } from '@angular/core';
import { PerfilLayout } from "../../../layout/perfilLayout/perfilLayout";
import { FormGroup, FormBuilder, ReactiveFormsModule } from '@angular/forms';
import { HttpClient } from "@angular/common/http";
import { AuthService } from "../../../services/auth.service";

@Component({
  selector: 'app-configuracion',
  standalone: true,
  imports: [PerfilLayout, ReactiveFormsModule],
  templateUrl: './configuracion.html',
  styleUrls: ['./configuracion.css', '../../../styles/userStyles.css'],
})
export class Configuracion {
  form: FormGroup;
  originalData: any = null;
  editingField: string | null = null;
  editingFields = new Set<string>();
  private readonly apiUrl = "http://localhost:8000";
  
  constructor(private fb: FormBuilder, private http: HttpClient, private authService: AuthService) {
    this.form = this.fb.group({
      nombre: [{value: '', disabled: true}],
      apellido: [{value: '', disabled: true}],
      nacimiento: [{value: '', disabled: true}],
      correo: [{value: '', disabled: true}],
      oldContraseña: [{value: '', disabled: true}],
      newContraseña: [{value: '', disabled: true}],
      telefono: [{value: '', disabled: true}],
      direccion: [{value: '', disabled: true}],
    });
  }
  ngOnInit() {
    this.loadUserData();
  }
  // Funcion para cargar los datos del usuario
  loadUserData() {
    // Acabar con los datos reales de cada usuario recogidos del backend
    this.http.get<any>(`${this.apiUrl}/usuarios/perfil/me`, { headers: { Authorization: `Bearer ${this.authService.getToken()}` } }).subscribe({
      next: (res) => {
        const userData = {
          nombre: res.nombre ?? res.username ?? '',
          apellido: res.surname ?? '',
          nacimiento: res.nacimiento ?? res.fecha_nacimiento ?? '',
          correo: res.correo ?? res.mail ?? '',
          oldContraseña: '',
          newContraseña: '',
          telefono: res.telefono ?? '',
          direccion: res.direccion ?? ''
        };

        this.originalData = structuredClone(userData);
        this.form.reset(userData);
        this.form.disable();
        this.form.markAsPristine();
        this.editingField = null;
      },
      error: (err) => {
        console.error(err);
      }
    });
  }
  // Funcion que comprueba si un campo se esta editando y retorna true o false en funcion del campo al que hayamos pulsado
  isEditing(field: string): boolean {
    return this.editingFields.has(field);
  }

  // Funcion para cambiar el campo que estamos editando
  toggleEdit(field: string) {
    const control = this.form.get(field);
    if(!control) return;

    if(this.editingFields.has(field)){
      this.cancelField(field);
      return;
    }
    // Si se vuelve a pulsar sobre el mismo campo que estamos editando cancelamos la edicion de ese campo
    control?.enable();
    this.editingFields.add(field);
  }

  // Funcion para cancelar la edicion del campo seleccionado
  cancelField(field: string) {
    const control = this.form.get(field);
    if(!control || !this.originalData) return ;

    control.setValue(this.originalData[field]);
    control.disable();
    this.editingFields.delete(field);

    if(this.editingFields.size === 0) this.form.markAsPristine();

  }

  // Funcion para cancelar todos los cambios realizados en el formulario
  cancelAll(){
    if(!this.originalData) return;

    this.form.reset(this.originalData);
    this.form.disable();
    this.editingFields.clear();
    this.form.markAsPristine();

  }

  // Comprobacion para saber si se ha realizado algun cambio en el formulario y activar el boton de guardado
  hasAnyChanges() {
    return this.form.dirty;
  }

  // Funcion para guardar los cambios realizados en el perfil del usuario
  
  saveChanges(){
    if(this.form.pristine) return;

    const updatedData = this.form.getRawValue();
    // Cambiamos la informacion original del formulario por la nueva informacion
    this.sendDataToBackend(updatedData);

    this.originalData = structuredClone(updatedData);
    this.form.disable();
    this.editingFields.clear();
    this.form.markAsPristine();
    this.loadUserData();

  }
  // Funcion para enviar la nueva informacion al backend y guardar los cambios realizados
  sendDataToBackend(data: any) {
    // Lógica para enviar los datos al backend
    this.http.put(`${this.apiUrl}/usuarios/perfil/editarPerfil`, data, { headers: { Authorization: `Bearer ${this.authService.getToken()}` } }).subscribe({
      next: (res) => {
        console.log('Datos actualizados en el backend:', res);
      },
      error: (err) => {
        console.error('Error al actualizar datos en el backend:', err);
      }
    });
  }
}
