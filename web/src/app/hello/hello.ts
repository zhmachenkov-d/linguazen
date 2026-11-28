import { HttpClient } from '@angular/common/http';
import { Component, inject, OnInit, signal } from '@angular/core';

@Component({
  selector: 'app-hello',
  templateUrl: './hello.html',
  styleUrl: './hello.scss',
})
export class Hello implements OnInit {
  private readonly http = inject(HttpClient);
  protected readonly status = signal('');

  ngOnInit(): void {
    this.http.get<{ status: string }>('/api/health').subscribe({
      next: (body) => this.status.set(body.status),
      error: () => this.status.set(''),
    });
  }
}
