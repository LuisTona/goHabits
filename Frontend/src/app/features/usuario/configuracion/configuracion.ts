import { Component } from '@angular/core';
import { PerfilLayout } from "../../../layout/perfilLayout/perfilLayout";
import { FormGroup, FormBuilder, ReactiveFormsModule } from '@angular/forms';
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

  
  constructor(private fb: FormBuilder) {
    this.form = this.fb.group({
      nombre: [{value: '', disabled: true}],
      apellido: [{value: '', disabled: true}],
      nacimiento: [{value: '', disabled: true}],
      correo: [{value: '', disabled: true}],
      contraseña: [{value: '', disabled: true}],
      telefono: [{value: '', disabled: true}],
      direccion: [{value: '', disabled: true}],
    });
  }

  // Funcion para cargar los datos del usuario
  loadUserData() {
    // Acabar con los datos reales de cada usuario recogidos del backend
    // this.originalData = structuredClone(user/JSON.parse(etc...));
    this.originalData = structuredClone('userDataFromBackend');
    this.form.reset(this.originalData);
    this.form.disable();
    this.form.markAsPristine();
    this.editingField = null;
  }
  // Funcion que comprueba si un campo se esta editando y retorna true o false en funcion del campo al que hayamos pulsado
  isEditing(field: string): boolean {
    return this.editingField === field;
  }

  // Funcion para cambiar el campo que estamos editando
  toggleEdit(field: string) {
    if(this.editingField === field){
      this.cancelFiel(field);
      return;
    }
    // Si se vuelve a pulsar sobre el mismo campo que estamos editando cancelamos la edicion de ese campo
    if(this.editingField) this.cancelFiel(this.editingField);

    const control = this.form.get(field);
    control?.enable();
    this.editingField = field;
  }

  // Funcion para cancelar la edicion del campo seleccionado
  cancelFiel(field: string) {
    const control = this.form.get(field);

    if(!control || !this.originalData) return ;

    control.setValue(this.originalData[field]);
    control.disable();
    
    if(this.editingField === field) this.editingField = null;

    this.form.markAsPristine();

  }

  // Funcion para cancelar todos los cambios realizados en el formulario
  cancelAll(){
    if(!this.originalData) return;

    this.form.reset(this.originalData);
    this.form.disable();
    this.editingField = null;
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
    this.originalData = structuredClone(updatedData);
    this.form.markAsPristine();
    this.form.disable();
    this.editingField = null;
    this.loadUserData();

    this.sendDataToBackend(updatedData);
  }
  // Funcion para enviar la nueva informacion al backend y guardar los cambios realizados
  sendDataToBackend(data: any) {
    // Lógica para enviar los datos al backend
    
    console.log('Enviando datos al backend:', data);
  }
}
