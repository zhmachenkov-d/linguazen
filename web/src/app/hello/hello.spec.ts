import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { Hello } from './hello';

describe('Hello', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [Hello],
      providers: [provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();
  });

  it('shows health status ok from /api/health', () => {
    const fixture = TestBed.createComponent(Hello);
    const http = TestBed.inject(HttpTestingController);
    fixture.detectChanges();

    const req = http.expectOne('/api/health');
    expect(req.request.method).toBe('GET');
    req.flush({ status: 'ok' });
    fixture.detectChanges();

    const el = fixture.nativeElement as HTMLElement;
    expect(el.querySelector('#health-status')?.textContent).toBe('ok');
    http.verify();
  });

  it('keeps empty status when /api/health fails', () => {
    const fixture = TestBed.createComponent(Hello);
    const http = TestBed.inject(HttpTestingController);
    fixture.detectChanges();

    const req = http.expectOne('/api/health');
    req.flush('down', { status: 502, statusText: 'Bad Gateway' });
    fixture.detectChanges();

    const el = fixture.nativeElement as HTMLElement;
    expect(el.querySelector('#health-status')?.textContent).toBe('');
    http.verify();
  });
});
